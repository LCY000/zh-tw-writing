# 2026-11-12 實作者調整：Codex 審查指出「回調」（價格回調）與「棧」（棧橋、貨棧）台灣也有正常用法，
# 依待辦第十二項的收錄門檻移到看語意判斷，所以把這幾題對「回調」「棧」的預期從 term.direct 改成 term.context。
# 之後 Claude 審查指出「數組」（分成數組）、「插件」（DIP 插件）也一樣，同樣改成 term.context。
CASES = [
    dict(
        name="檔案開頭的中英文混合中繼資料不算內文",
        ext="md",
        text='---\ntitle: 軟件測試報告\ntags: [中文,英文]\nversion:版本甲\n---\n本報告比較測試結果，說明限制，提出改善建議。\n',
        miss=[("term.direct", "軟件"), ("punct.halfwidth", ""), ("punct.cjk_space", "")],
        why="待辦第一項；只略過檔案開頭成對的 frontmatter。",
    ),
    dict(
        name="正文中的成對分隔線不能當成開頭的中繼資料",
        ext="md",
        text="本報告先說明測試目的，再列出觀察結果。\n\n---\n舊版軟件仍由原廠維護。\n---\n\n後續測試沿用相同條件，方便比較結果。\n",
        hit=[("term.direct", "軟件")],
        why="待辦第一項；frontmatter 僅限檔案開頭，不能吞掉正文。",
    ),
    dict(
        name="雙星號粗體句尾的必要空格保留但普通多餘空格仍提醒",
        ext="md",
        text="**採購方式已確認。** SANS 的報告另列比較資料。\n\n測試完成， 接著整理結果。\n",
        hit=[("punct.fw_space", "完成， 接著")],
        miss=[("punct.fw_space", "已確認。")],
        why="待辦第二項；僅排除標記夾在全形標點與空格之間的情況。",
    ),
    dict(
        name="單星號句尾空格保留且底線強調不遮蔽標點前的錯誤空格",
        ext="md",
        text="*測試範圍已確認。* 本次涵蓋兩種情境。\n\n__測試結果__ ，仍須交由主管複核。\n",
        hit=[("punct.fw_space", "，仍須")],
        miss=[("punct.fw_space", "已確認。")],
        why="待辦第二項；單星號明列為例外。底線題測的是逗號前的多餘空格，不推定 __ 句尾空格是否適用例外。",
    ),
    dict(
        name="引文內的中文空格略過但同段引文外的空格仍提醒",
        ext="md",
        text="原文寫道：「本研究在 第七節比較結果。」本報告在 第八節補充限制。\n",
        hit=[("punct.cjk_gap", "在 第八")],
        miss=[("punct.cjk_gap", "在 第七")],
        why="待辦第三項；引號內原文摘錄是例外，例外不能延伸到引號外。",
    ),
    dict(
        name="表格欄界的空格略過但儲存格內的中文空格仍提醒",
        ext="md",
        text="| 檢查位置 | 結果 |\n| --- | --- |\n| 正文在 第七節 | 已完成 |\n",
        hit=[("punct.cjk_gap", "在 第七")],
        miss=[("punct.cjk_gap", "位置 | 結果"), ("punct.cjk_gap", "七節 | 已")],
        why="待辦第三、六項；表格分隔是例外，儲存格內容仍須檢查。",
    ),
    dict(
        name="小數後直接接電力傳輸與容量單位都應提醒",
        ext="md",
        text="機房尖峰負載為 2.5MW，備援設備可供應 800VDC。\n\n傳輸速率為 1.25Gbps，儲存容量為 0.5TB。\n",
        hit=[("punct.unit", "2.5MW"), ("punct.unit", "800VDC"), ("punct.unit", "1.25Gbps"), ("punct.unit", "0.5TB")],
        why="待辦第四項；數字包括小數，且不能只涵蓋最短的單位名稱。",
    ),
    dict(
        name="單位前已留空格且百分比與角度緊貼數字時不提醒",
        ext="md",
        text="額定功率為 5 MW，儲能容量為 2.5 MWh，傳輸速率為 10 Gbps。\n\n效率提高 15%，支架旋轉 90° 後固定。\n",
        miss=[("punct.unit", "")],
        why="待辦第四項；正確單位空格與 %、° 的明文例外。",
    ),
    dict(
        name="粗體標籤條列只有兩次時不達提醒門檻",
        ext="md",
        text="- **目的：**比較兩種方法。\n- **範圍**：限於既有資料。\n",
        miss=[("ai.bold_label", "")],
        why="待辦第五項；兩種標籤形式合計兩次仍不提醒。",
    ),
    dict(
        name="跨段的兩種粗體標籤條列合計三次時逐處提醒",
        ext="md",
        text="- **目的：**比較兩種方法。\n\n測試先確認資料來源，再安排執行時程。\n\n1. **範圍**：限於既有資料。\n2. **限制：**不含外部測試。\n",
        hit=[("ai.bold_label", "目的"), ("ai.bold_label", "範圍"), ("ai.bold_label", "限制")],
        why="待辦第五項；門檻按整份文件合計，清單項目包括有序清單。",
    ),
    dict(
        name="三段普通正文的粗體開頭不算粗體標籤條列",
        ext="md",
        text="**目的：**比較兩種方法。\n\n**範圍：**限於既有資料。\n\n**限制：**不含外部測試。\n",
        miss=[("ai.bold_label", "")],
        why="待辦第五項；檢查對象明定為清單項目開頭。",
    ),
    dict(
        name="巢狀行內標籤不切斷表格用語與圖說分號",
        ext="html",
        text="<html><body><h2>測試結果</h2><table><tr><th>工具</th><td>舊版軟<strong>件</strong>仍可使用。</td></tr></table><figure><figcaption>左：原始畫面；右：修正畫面。</figcaption></figure></body></html>",
        hit=[("term.direct", "軟件"), ("punct.semicolon", "畫面；右")],
        why="待辦第六、八項；可見文字須跨行內標籤接合，表格及圖說都要掃描。",
    ),
    dict(
        name="多層容器內的 span 卡片仍檢查弱提示密度",
        ext="html",
        text="<html><body><div class=\"cards\"><div><span>此外，本次測試涵蓋兩種環境，因此結果僅供內部比較。</span></div></div></body></html>",
        hit=[("ai.weak_dense", "此外")],
        why="待辦第六項與 ai-phrases.md；短於一百字的葉節點段落含兩個弱提示即達門檻。",
    ),
    dict(
        name="所有明列的非正文容器都略過但相鄰正文照常檢查",
        ext="html",
        text="<html><body><nav>視頻</nav><pre>鼠標</pre><code>硬盤</code><script>const note = '軟件';</script><style>/* 屏幕 */</style><p>舊版服務器仍待汰換。</p></body></html>",
        hit=[("term.direct", "服務器")],
        miss=[("term.direct", "視頻"), ("term.direct", "鼠標"), ("term.direct", "硬盤"), ("term.direct", "軟件"), ("term.direct", "屏幕")],
        why="待辦第六項；略過 nav、pre、code、script、style 及其內容。",
    ),
    dict(
        name="多值 class 的目錄與等寬容器連同子節點略過",
        ext="html",
        text='<html><body><div class="panel toc compact"><span>測試1。方法2。結果3。</span></div><table><tr><td class="query mono small"><span>"會議紀錄"，軟件</span></td><td>另一套軟件已停用。</td></tr></table></body></html>',
        hit=[("term.direct", "另一套軟件")],
        miss=[("punct.quotes", ""), ("punct.cjk_space", ""), ("rhythm.short_run", ""), ("term.direct", "會議紀錄")],
        why="待辦第六、十一項；mono、toc 在多值 class 中仍有效，排除範圍含後代節點。",
    ),
    dict(
        name="Markdown 標題與表格檢查用語標點但不計入節奏",
        ext="md",
        text="## 線程測試結果\n\n| 檢查內容 |\n| --- |\n| 首次測試完成。再次測試完成。最終測試完成。 |\n| 舊版軟件；新版工具。 |\n",
        hit=[("term.direct", "線程"), ("term.direct", "軟件"), ("punct.semicolon", "軟件；")],
        miss=[("rhythm.short_run", ""), ("rhythm.low_para", "")],
        why="待辦第六項；不同檢查採不同範圍，Markdown 標題與表格也不能漏用語。",
    ),
    dict(
        name="HTML 標題與儲存格短句不應造成內文節奏提醒",
        ext="html",
        text="<html><body><h2>線程測試完成。資料核對完成。結果複核完成。</h2><table><tr><th>軟件結果</th><td>首次測試完成。再次測試完成。最終測試完成。</td></tr></table></body></html>",
        hit=[("term.direct", "線程"), ("term.direct", "軟件")],
        miss=[("rhythm.short_run", ""), ("rhythm.low_para", "")],
        why="待辦第六項；標題和表格文字照掃用語，句子節奏只看內文段落。",
    ),
    dict(
        name="全部正文皆可抽取時仍應顯示涵蓋率而不警告偏低",
        ext="html",
        text="<html><body><p>本報告比較兩種方法，整理測試結果，說明已知限制。</p></body></html>",
        hit=[("_out", "涵蓋")],
        miss=[("_out", "涵蓋率偏低")],
        why="待辦第六項；涵蓋率必須明示，完整抽取的正文不應觸發低涵蓋警告。",
    ),
    dict(
        name="大量程式區塊只剩少量正文時警告涵蓋率偏低",
        ext="html",
        text="<html><body><pre>" + "測試資料欄位與匯出結果。" * 80 + "</pre><p>本次測試已完成。</p></body></html>",
        hit=[("_out", "涵蓋率偏低")],
        why="待辦第六項；推論分母為 body 全部可見文字，包含刻意略過的 pre，否則未定義的抽取缺漏才會降低涵蓋率。此分母仍須實作者確認。",
    ),
    dict(
        name="恰有三個句號且每句一個逗號的段落列入最低比例",
        ext="md",
        text="資料核對完成，測試準備開始。測試人員確認條件，隨即啟動量測。主管複核結果，核准後續作業。\n",
        hit=[("rhythm.low_para", "資料核對完成")],
        why="待辦第七項；至少三個句號的門檻包含三個，比例一低於二。",
    ),
    dict(
        name="兩個句號與平均恰為二的段落都不列最低比例",
        ext="md",
        text="資料核對完成。測試準備開始。\n\n人員核對資料，確認測試條件，再啟動量測。主管查看結果，核准後續作業，並通知現場。現場收到通知，完成交接手續，保留測試紀錄。\n",
        miss=[("rhythm.low_para", "")],
        why="待辦第七項；不足三個句號不算，比例門檻是嚴格小於二。",
    ),
    dict(
        name="Markdown 二三級標題各滿五句時分別指出局部節奏",
        ext="md",
        text="## 前測觀察\n\n資料已備妥。條件已確認。測試已完成。結果已複核。紀錄已封存。\n\n### 後測觀察\n\n資料完成核對，測試條件一致，現場完成準備，量測隨即開始。人員檢查讀值，比較兩次結果，確認沒有遺漏，接著填寫紀錄。主管查看紀錄，詢問測試條件，核對現場照片，再確認簽核內容。現場收到通知，安排設備維護，保留量測資料，並通知值班人員。值班人員到場，核對交接清單，確認設備狀態，完成交接程序。\n",
        hit=[("rhythm.section", "前測觀察")],
        miss=[("rhythm.section", "後測觀察")],
        why="待辦第七項與簡報的 rhythm.section 門檻；兩節均有五個句號，前節比例零，後節比例三。",
    ),
    dict(
        name="有兩節但各節只有四個句號時不發章節比例提醒",
        ext="md",
        text="## 前測觀察\n\n資料已備妥。條件已確認。測試已完成。結果已複核。\n\n## 後測觀察\n\n人員已到場。儀器已校正。量測已結束。紀錄已封存。\n",
        miss=[("rhythm.section", "")],
        why="待辦第七項與簡報的 rhythm.section 門檻；不能把兩節的句號合併來湊每節五句。",
    ),
    dict(
        name="HTML 章節比例不被另一節的逗號數稀釋",
        ext="html",
        text="<html><body><h2>前測紀錄</h2><p>資料已備妥。條件已確認。測試已完成。結果已複核。紀錄已封存。</p><h3>後測紀錄</h3><p>現場確認條件，核對儀器讀值，記下開始時間，安排後續量測。人員檢查資料，比對前次結果，確認量測範圍，再交由主管複核。主管查看結果，詢問測試過程，核對量測條件，完成本次簽核。現場收到通知，安排例行維護，保留原始資料，並交接設備。值班人員到場，查看測試紀錄，核對設備狀態，完成交接作業。</p></body></html>",
        hit=[("rhythm.section", "前測紀錄")],
        miss=[("rhythm.section", "後測紀錄")],
        why="待辦第七項；HTML 的 h2、h3 都是分節依據，正常節的比例三不能掩蓋前節。",
    ),
    dict(
        name="敘事段落連續列舉搜尋經過仍須提醒分號",
        ext="md",
        text="分析人員先搜尋公告；翻到第二頁後找到附件；最後核對發布日期。\n",
        hit=[("punct.semicolon", "先搜尋公告；"), ("punct.semicolon", "找到附件；")],
        why="待辦第八項；有先後經過的敘事列舉不屬於分工或規格對照的並列例外。",
    ),
    dict(
        name="沒有章節標題的 HTML 用語提醒仍須帶原始行號",
        ext="html",
        text="<html>\n<body>\n<p>測試已完成。</p>\n<p>舊版軟件仍待汰換。</p>\n</body>\n</html>\n",
        hit=[("term.direct", "軟件"), ("term.direct", "第 4 行")],
        why="待辦第十項；文件沒有 h2 或 h3，故只能提供原始行號。行號格式採簡報所示的『第 5 行』。",
    ),
    dict(
        name="正確台灣用語遮罩後仍抓得到同句真正的中國用語",
        ext="md",
        text="網域名稱已核對，另一個域名仍待確認。\n\n網域產生演算法已完成測試，舊算法仍待比較。\n",
        hit=[("term.direct", "另一個域名"), ("term.direct", "舊算法")],
        miss=[("term.direct", "「網域名稱」→"), ("term.direct", "「演算法」→")],
        why="待辦第十一項；同句放入遮罩詞與真正錯誤，確認遮罩不會吃掉整句。miss 限制錯誤的替換詞頭，因正確詞可能出現在真正錯誤的前後文中。",
    ),
    dict(
        name="低中文比例的長英文引文不算長句但引文外長句仍提醒",
        ext="md",
        text="原報告寫道：「" + "The audit team reviewed the records and retained the evidence for later inspection. " * 4 + "」\n\n本次查核涵蓋資料來源，包含量測條件，包含權限設定，包含備份程序，包含回復作業，包含交接紀錄，包含維護時程，包含人員訓練。\n",
        hit=[("rhythm.long", "本次查核涵蓋")],
        miss=[("rhythm.long", "audit team")],
        why="待辦第十一項；純英文長引文低於百分之三十，外部中文句則有七個逗號，應獨立提醒。",
    ),
    dict(
        name="新增直接改用詞涵蓋資料結構與程式設計術語",
        ext="md",
        text="開發人員以數組保存讀值。\n\n舊版使用二叉樹組織索引。\n\n異步工作結束後執行回調。\n\n測試人員核對構造函數與析構函數的執行順序。\n\n本次檢查涵蓋字段與元數據。\n",
        hit=[("term.context", "「數組」"), ("term.direct", "「二叉樹」"), ("term.direct", "「異步」"), ("term.context", "「回調」"), ("term.direct", "「構造函數」"), ("term.direct", "「析構函數」"), ("term.direct", "「字段」"), ("term.direct", "「元數據」")],
        why="待辦第十二項；新詞即使尚未進入現有詞庫，也應依待辦提醒。",
    ),
    dict(
        name="新增直接改用詞涵蓋介面硬體與部署用語",
        ext="html",
        text="<html><body><p>測試人員查看復選框與下拉菜單。</p><p>設備更新固件後重新啟動。</p><p>管理員載入配置文件，再安裝插件。</p><p>部署人員核對網關與端口。</p><p>影片測試記錄分辨率與幀率。</p></body></html>",
        hit=[("term.direct", "「復選框」"), ("term.direct", "「下拉菜單」"), ("term.direct", "「固件」"), ("term.direct", "「配置文件」"), ("term.context", "「插件」"), ("term.direct", "「網關」"), ("term.direct", "「端口」"), ("term.direct", "「分辨率」"), ("term.direct", "「幀率」")],
        why="待辦第十二項；跨不同段落確認新增術語，不以現有詞庫作為收錄上限。",
    ),
    dict(
        name="新詞例外與同段真正命中必須分開處理",
        ext="md",
        text="研究人員比較比特幣交易與比特編碼。\n\n團隊在線上會議討論在線服務。\n\n旅客在客棧休息，工程師則檢查棧結構。\n",
        hit=[("term.direct", "「比特」"), ("term.direct", "「在線」"), ("term.context", "「棧」")],
        miss=[("term.direct", "「比特幣」→"), ("term.direct", "「在線上」→"), ("term.direct", "「客棧」→")],
        why="待辦第十一、十二項；例外僅限相應位置，不應使同段其他出現位置全部失效。搭配下一題確認例外本身不報。",
    ),
    dict(
        name="比特幣在線上與客棧單獨出現時完全不報直接改用",
        ext="md",
        text="研究人員在線上會議討論比特幣交易，會後前往客棧休息。\n",
        miss=[("term.direct", "")],
        why="待辦第十二、十四項；三個明列例外的獨立誤報回歸題。",
    ),
    dict(
        name="看語意詞在正常與技術意義中每一處都列前後文",
        ext="md",
        text="訪問居民之後，研究人員整理筆記。\n\n訪問資料庫之前，系統先確認權限。\n\n調用公務車需要主管核准。\n\n調用函式時必須帶入識別碼。\n",
        hit=[("term.context", "訪問居民"), ("term.context", "訪問資料庫"), ("term.context", "調用公務車"), ("term.context", "調用函式")],
        miss=[("term.direct", "「訪問」"), ("term.direct", "「調用」")],
        why="待辦第九項第 5 點、第十三項；腳本逐處列舉，人工再依上下文決定改不改。此題只驗證人工流程所需資訊，不宣稱能驗證人工審查。",
    ),
    dict(
        name="交互與遠程的正常複合詞仍供語意審查而不能直接判錯",
        ext="md",
        text="研究人員分析交互作用，並比較兩種模型。\n\n設計團隊檢查交互介面，記下操作問題。\n\n國防報告討論遠程飛彈的部署條件。\n\n管理員透過遠程連線進入測試環境。\n",
        hit=[("term.context", "交互作用"), ("term.context", "交互介面"), ("term.context", "遠程飛彈"), ("term.context", "遠程連線")],
        miss=[("term.direct", "「交互」"), ("term.direct", "「遠程」")],
        why="待辦第十二項收錄門檻、第十三項；兩詞已明確移到看語意表，台灣正常用法也先列上下文供人工確認。",
    ),
    dict(
        name="直接改用的新詞與語意詞在引文書名內都略過",
        ext="md",
        text="作者引用「線程與調用的測試」，並附上《數組與函數入門》的頁碼。\n\n測試人員另行核對原始資料，確認引用內容一致。\n",
        miss=[("term.direct", ""), ("term.context", "")],
        why="待辦第十二、十三、十四項與 SKILL.md 檢查方式；擴充詞庫仍須保留引文及書名例外。",
    ),
    dict(
        name="台灣替換詞遮罩也避免其中子字串被列成語意問題",
        ext="md",
        text="工程師核對驅動程式與控制代碼，確認人工智慧模組的行為符合預期。\n\n本次測試使用演算法比較兩組資料，再核對網域名稱。\n",
        miss=[("term.direct", ""), ("term.context", "「代碼」")],
        why="待辦第十一、十二、十四項；正確詞遮罩從改用欄產生且所有規則適用，控制代碼不應再因內含代碼而報。",
    ),
    dict(
        name="HTML 不同容器中的兩次對比句都要列出",
        ext="html",
        text="<html><body><p>本次差異不是設備故障，而是測試條件改變。</p><table><tr><td>延遲不是資料遺失，而是佇列等待造成。</td></tr></table></body></html>",
        hit=[("ai.contrast", "不是設備故障"), ("ai.contrast", "不是資料遺失")],
        why="待辦第六、十四項；全文重複對比句須跨內文與表格累計，達門檻後每處都列出。",
    ),
    dict(
        name="短卡片只有一個弱提示時不算密集",
        ext="html",
        text="<html><body><div><span>此外，本次測試只涵蓋內部環境。</span></div></body></html>",
        miss=[("ai.weak_dense", "")],
        why="待辦第六、十四項與 ai-phrases.md；擴大抽取範圍後仍須保留弱提示密度門檻。",
    ),
    dict(
        name="引文內的套話略過但標題與圖說外的套話及歸因照報",
        ext="html",
        text="<html><body><p>作者原文為「值得注意的是，樣本仍待增加」。</p><h2>綜上所述</h2><figure><figcaption>研究顯示，樣本數會影響估計結果。</figcaption></figure></body></html>",
        hit=[("ai.strong", "綜上所述"), ("ai.source", "研究顯示")],
        miss=[("ai.strong", "值得注意的是")],
        why="待辦第六、十四項與 SKILL.md；引文例外保留。推論套話檢查也掃描已抽取的標題與圖說，待辦只明確限制節奏範圍。",
    ),
    dict(
        name="既有破折號引號與間隔號規則在擴充後仍保留",
        ext="md",
        text='本次測試——包含兩種環境——已經完成。\n\n作者把結果稱為“初步成果”。\n\n書目收錄馬克·吐溫的作品。\n',
        hit=[("punct.dash_form", "——"), ("punct.quotes", "初步成果"), ("punct.interpunct", "馬克·吐溫")],
        why="待辦第十四項與 SKILL.md 第一、五節；固定題庫保留既有規則的漏抓回歸題。",
    ),
    # ---------- v1.3.0（2026-11-25）----------
    {'name': 'v130_複合詞完整命中不拆詞',
     'ext': 'md',
     'text': '視頻通話結束後，用激光打印機輸出紀錄，備用設備是打印機。',
     'hit': [('term.direct', '「視頻通話」→「視訊通話」'),
             ('term.direct', '「激光打印機」→「雷射印表機」'),
             ('term.direct', '「打印機」→「印表機」')],
     'miss': [('term.direct', '「視頻」→'), ('term.direct', '「激光」→'), ('term.direct', '「打印」→')],
     'why': '待辦二十八要求長詞優先。'},
    {'name': 'v130_新增直接用語',
     'ext': 'md',
     'text': '用移動支付結帳，掃描二維碼，將賬單寄到郵箱，應聘時帶駕駛證。',
     'hit': [('term.direct', '「移動支付」'),
             ('term.direct', '「二維碼」'),
             ('term.direct', '「賬單」'),
             ('term.direct', '「郵箱」'),
             ('term.direct', '「駕駛證」'),
             # 2026-11-25 維護者修改：Codex 審查指出台灣的「應聘」也指接受聘請（應聘回國任教），
             # 依「台灣有正常用法就不放直接改用」移到看語意判斷，預期跟著改。
             ('term.context', '「應聘」')],
     'miss': [('term.direct', '「應聘」')],
     'why': 'terms.md 直接改用表新增詞。'},
    {'name': 'v130_台灣正常替換詞',
     'ext': 'md',
     'text': '視訊通話結束後，用雷射印表機與掃描器整理帳單，透過行動支付結帳。',
     'hit': [],
     'miss': [('term.direct', ''), ('term.glyph', '')],
     'why': 'terms.md 改用欄是正常台灣用語。'},
    {'name': 'v130_正常語意也供確認',
     'ext': 'md',
     'text': '音頻放大器已接妥，排水渠道暢通，保安林巡查與飛機保修分別辦理。',
     'hit': [('term.context', '「音頻」'),
             ('term.context', '「渠道」'),
             ('term.context', '「保安」'),
             ('term.context', '「保修」')],
     'miss': [('term.direct', '')],
     'why': 'terms.md 看語意判斷要求逐處列出，正常意義不能直接判錯。'},
    {'name': 'v130_週次與周年周邊',
     'ext': 'md',
     'text': '本周整理報告，上周已盤點，下周測試，周末不開放。周年活動在周邊場地舉行。',
     'hit': [('term.context', '「本周」'),
             ('term.context', '「上周」'),
             ('term.context', '「下周」'),
             ('term.context', '「周末」')],
     'miss': [('term.direct', ''), ('term.context', '「周年」'), ('term.context', '「周邊」')],
     'why': '待辦二十八：週次列語意詞，周年、周邊正確。'},
    {'name': 'v130_新增略過詞',
     'ext': 'md',
     'text': '比特犬留在小區域，生死機制另行討論，批發貨品已送抵，本科系整理本周刊，台式機車停在門口。',
     'hit': [],
     'miss': [('term.direct', ''), ('term.context', '')],
     'why': 'terms.md 比對時略過的詞明列上述詞語。'},
    {'name': 'v130_略過只限正確位置',
     'ext': 'md',
     'text': '台式機車停在門口，台式機放在桌上。批發貨品先點收，下午再發貨。',
     'hit': [('term.direct', '「台式機」→「桌上型電腦」'), ('term.direct', '「發貨」→「出貨」')],
     'miss': [],
     'why': 'terms.md 略過詞應只保護相應位置，同段真正錯詞仍報（推論）。'},
    {'name': 'v130_易混淆字形',
     'ext': 'md',
     'text': '内頁已録入，請閲讀税額説明，確認帳户。',
     'hit': [('term.glyph', '「内」→「內」'),
             ('term.glyph', '「録」→「錄」'),
             ('term.glyph', '「閲」→「閱」'),
             ('term.glyph', '「税」→「稅」'),
             ('term.glyph', '「説」→「說」'),
             ('term.glyph', '「户」→「戶」')],
     'miss': [],
     'why': 'terms.md 台灣慣用字形表逐字明列。'},
    {'name': 'v130_引文書名字形豁免',
     'ext': 'md',
     'text': '作者引述「裏面有綫」，參考《爲學札記》與〈羣體觀察〉。正文裏面仍需修正。',
     'hit': [('term.glyph', '「裏」→「裡」')],
     'miss': [('term.glyph', '「綫」→'), ('term.glyph', '「爲」→'), ('term.glyph', '「羣」→')],
     'why': 'SKILL.md 檢查方式：引文與書名內字形略過，正文照報。'},
    {'name': 'v130_台灣正字及語意陷阱',
     'ext': 'md',
     'text': '裡面的線已接妥，為了衛生而清理床面。幹部保持乾淨，皇后走過鄰里，頭髮已整理。',
     'hit': [],
     'miss': [('term.glyph', '')],
     'why': 'terms.md 改用欄正常；簡轉繁語意陷阱明定腳本不檢查。'},
    {'name': 'v130_HTML字形與程式碼',
     'ext': 'html',
     'text': '<html><body><h1>啓用通知</h1><table><tr><td>衆人到齊</td></tr></table><pre>裏綫爲</pre></body></html>',
     'hit': [('term.glyph', '「啓」→「啟」'), ('term.glyph', '「衆」→「眾」')],
     'miss': [('term.glyph', '「裏」→'), ('term.glyph', '「綫」→'), ('term.glyph', '「爲」→')],
     'why': 'SKILL.md：標題與表格可見文字要檢查，程式碼略過。'},
    {'name': 'v130_零寬與非檔首BOM',
     'ext': 'txt',
     'text': '甲\u200b乙\u200c丙\u200d丁\ufeff戊\u2060己。',
     'hit': [('trace.invisible', 'U+200B'),
             ('trace.invisible', 'U+200C'),
             ('trace.invisible', 'U+200D'),
             ('trace.invisible', 'U+FEFF'),
             ('trace.invisible', 'U+2060')],
     'miss': [],
     'why': '待辦三十明列的隱形字元。'},
    {'name': 'v130_特殊空白與標籤範圍端點',
     'ext': 'txt',
     'text': '甲\xa0乙\u2009丙\u202f丁\U000e0000戊\U000e007f己。',
     'hit': [('trace.invisible', 'U+00A0'),
             ('trace.invisible', 'U+2009'),
             ('trace.invisible', 'U+202F'),
             ('trace.invisible', 'E0000'),
             ('trace.invisible', 'E007F')],
     'miss': [],
     'why': '待辦三十指定特殊空白與 U+E0000–U+E007F，含兩端。'},
    {'name': 'v130_檔首BOM豁免',
     'ext': 'txt',
     'text': '\ufeff本次盤點已完成，結果另行通知。',
     'hit': [],
     'miss': [('trace.invisible', '')],
     'why': '待辦三十明列檔首 BOM 除外。'},
    {'name': 'v130_工具引用與參數',
     'ext': 'md',
     'text': '結果如下 [cite: 1]，來源為 oaicite 與 turn0search0。詳見 '
             'https://example.com/report?utm_source=chatgpt.com 。',
     'hit': [('trace.tool', '[cite: 1]'),
             ('trace.tool', 'oaicite'),
             ('trace.tool', 'turn0search0'),
             ('trace.tool', 'utm_source=chatgpt.com')],
     'miss': [],
     'why': '待辦三十明列四種工具痕跡。'},
    {'name': 'v130_三種佔位',
     'ext': 'md',
     'text': '負責人：【請在此處填寫】\n\n日期：TBD\n\n核准人：XXX',
     'hit': [('trace.placeholder', '【請在此處填寫】'),
             ('trace.placeholder', 'TBD'),
             ('trace.placeholder', 'XXX')],
     'miss': [],
     'why': '待辦三十明列三種未填佔位。'},
    {'name': 'v130_程式碼痕跡略過',
     'ext': 'md',
     'text': '範例資料如下。\n'
             '\n'
             '```text\n'
             '甲\u200b乙\n'
             '[cite: 1] oaicite turn0search0\n'
             'https://example.org/?utm_source=chatgpt.com\n'
             'TBD XXX 【請在此處填寫】\n'
             '```\n'
             '\n'
             '行內範例是 `TBD`。',
     # 2026-11-25 維護者修改：SKILL.md 補寫「看不見的字元連程式碼一起檢查」，程式碼裡的零寬空格同樣會讓指令出錯，
     # 所以零寬空格改成要報，工具痕跡與佔位文字在程式碼裡仍然不報。
     'hit': [('trace.invisible', 'U+200B')],
     'miss': [('trace.tool', ''), ('trace.placeholder', '')],
     'why': 'SKILL.md 檢查方式通則：程式碼不檢查。'},
    {'name': 'v130_引號不豁免痕跡',
     'ext': 'md',
     'text': '原文寫成「甲\u200b乙 [cite: 1] TBD」，交付前仍須檢查。',
     'hit': [('trace.invisible', 'U+200B'), ('trace.tool', '[cite: 1]')],
     # 2026-11-25 維護者修改：SKILL.md 把佔位文字列入引文豁免（引文照原文，討論佔位文字的文件也會用引號引用），
     # 所以引文裡的 TBD 改成不報。看不見的字元與工具痕跡在引文裡照報。
     'miss': [('trace.placeholder', 'TBD')],
     'why': 'SKILL.md 列出的引號豁免未包括痕跡（推論）。'},
    {'name': 'v130_正常空白乾淨網址',
     'ext': 'txt',
     'text': '本次由林澄禾整理，資料放在 https://example.org/report 。\n\n請於開會前讀完。',
     'hit': [],
     'miss': [('trace.invisible', ''), ('trace.tool', ''), ('trace.placeholder', '')],
     'why': '一般空格、換行與乾淨網址不屬待辦三十列出的痕跡。'},
    {'name': 'v130_潤稿數字替換',
     'ext': 'md',
     'text': '本次共檢查 19 台設備，結果已存檔。',
     'hit': [('fact.missing', '17'), ('fact.added', '19')],
     'miss': [],
     'why': '待辦三十一比較數字遺失與新增。',
     'source': '本次共檢查 17 台設備，結果已存檔。',
     'source_ext': 'md'},
    {'name': 'v130_潤稿重複事實少一次',
     'ext': 'md',
     'text': '封面寫 23 台設備，內文僅說完成盤點。',
     'hit': [('fact.missing', '23')],
     'miss': [('fact.added', '')],
     'why': 'SKILL.md 明定原稿有、改寫稿比較少，應比較出現次數。',
     'source': '封面寫 23 台設備，內文也記載 23 台設備。',
     'source_ext': 'md'},
    {'name': 'v130_潤稿信箱網址版本',
     'ext': 'md',
     'text': '版本為 v2.4.2，通知寄往 review@example.org，紀錄在 https://example.org/new 。',
     'hit': [('fact.missing', 'v2.4.1'),
             ('fact.added', 'v2.4.2'),
             ('fact.missing', 'audit@example.com'),
             ('fact.added', 'review@example.org'),
             ('fact.missing', 'https://example.com/old'),
             ('fact.added', 'https://example.org/new')],
     'miss': [],
     'why': '待辦三十一明列版本、信箱、網址。',
     'source': '版本為 v2.4.1，通知寄往 audit@example.com，紀錄在 https://example.com/old 。',
     'source_ext': 'md'},
    {'name': 'v130_潤稿引文程式碼改動',
     'ext': 'md',
     'text': '作者寫道：「直接發布。」\n\n```text\nstatus = ready\n```',
     'hit': [('fact.missing', '先查核'),
             ('fact.added', '直接發布'),
             ('fact.missing', 'pending'),
             ('fact.added', 'ready')],
     'miss': [],
     'why': 'SKILL.md 潤稿比對包含引文及程式碼。',
     'source': '作者寫道：「先查核，再發布。」\n\n```text\nstatus = pending\n```',
     'source_ext': 'md'},
    {'name': 'v130_正常潤稿無差異',
     'ext': 'md',
     'text': '林澄禾整理了本次共 37 筆紀錄，詳見 https://example.com/log 。',
     'hit': [],
     'miss': [('fact.missing', ''), ('fact.added', ''), ('fact.count', '')],
     'why': '正常潤稿保留抽取事實，不應產生差異。',
     'source': '本次由林澄禾整理紀錄，共 37 筆，詳見 https://example.com/log 。',
     'source_ext': 'md'},
    {'name': 'v130_英翻中保留事實',
     'ext': 'md',
     'text': '虛構的霧谷團隊使用 v3.2.1 檢查 41 筆紀錄，可寄信至 team@example.org 或查看 https://example.org/report 。',
     'hit': [],
     'miss': [('fact.missing', ''), ('fact.added', ''), ('fact.count', '')],
     'why': '待辦三十一：英翻中仍比數字、網址、信箱、版本。',
     'source': 'Mistvale reviewed 41 records with v3.2.1. Contact team@example.org or visit '
               'https://example.org/report for details.',
     'source_ext': 'md'},
    {'name': 'v130_英翻中日期正規化',
     'ext': 'md',
     'text': '虛構的霧谷團隊將在審查完成後，於 2026 年 11 月 25 日發布報告。',
     'hit': [],
     'miss': [('fact.missing', ''), ('fact.added', '')],
     'why': 'SKILL.md 現行檢查方式明定英翻中日期換算後比較，與待辦三十一早期描述不同。',
     'source': 'The fictional Mistvale team will publish the report on 2026-11-25 after the review is '
               'complete.',
     'source_ext': 'md'},
    {'name': 'v130_英翻中引文程式碼不比內容',
     'ext': 'md',
     'text': '虛構的霧谷團隊寫道：「發布前先審查。」\n\n```text\nstatus = ready\n```',
     'hit': [],
     'miss': [('fact.missing', ''), ('fact.added', ''), ('fact.count', '')],
     'why': 'SKILL.md：原稿中文低於 30% 當英翻中，不比引文及程式碼區塊內容，區塊數量仍比。',
     'source': 'The fictional Mistvale team wrote: "Review before release."\n'
               '\n'
               '```text\n'
               'status = pending\n'
               '```',
     'source_ext': 'md'},
    {'name': 'v130_四類結構數量差異',
     'ext': 'md',
     'text': '# 改寫紀錄\n\n| 欄位 | 結果 |\n|---|---|\n| 甲 | 通過 |\n',
     'hit': [('fact.count', '標題'),
             ('fact.count', '表格列'),
             ('fact.count', '連結'),
             ('fact.count', '程式碼區塊')],
     'miss': [],
     'why': '待辦三十一與 SKILL.md 明列四種結構數量。',
     'source': '# 原始紀錄\n'
               '\n'
               '## 觀察\n'
               '\n'
               '| 欄位 | 結果 |\n'
               '|---|---|\n'
               '| 甲 | 通過 |\n'
               '| 乙 | 通過 |\n'
               '\n'
               '[證據](https://example.org/a)\n'
               '\n'
               '```text\n'
               'ready\n'
               '```',
     'source_ext': 'md'},
    {'name': 'v130_第一行各類總數',
     'ext': 'md',
     'text': '值得注意的是，裏面的打印機尚待維修；明天再確認。TBD',
     'hit': [('_first', '總數：'),
             ('_first', '強提示 1'),
             ('_first', '分號 1'),
             ('_first', '台灣用語'),
             ('_first', '痕跡 1')],
     'miss': [],
     'why': '待辦三十六與 SKILL.md：第一行先列各類提醒總數。'},
    {'name': 'v130_分號內有逗號應升層級',
     'ext': 'md',
     'text': '查核發現兩個問題：一台設備未設密碼，任何人都能操作；另一台設備未接電源，無法啟動。',
     # 2026-11-25 維護者修改：使用者 2026-11-25 決定分號規則改成「自己寫的內文不用分號，重寫整句」，不再建議拆成句號，提醒文字跟著改，預期改成新的寫法。
     'hit': [('punct.semicolon', '未設密碼'), ('_out', '其中一項有逗號時把短的放前面')],
     'miss': [('punct.semicolon', '改成逗號')],
     'why': '待辦三十九：每項內部已有逗號，分號應改句號或條列，不降成逗號。'},
    {'name': 'v130_敘事分號仍提醒連貫改寫',
     'ext': 'md',
     'text': '查詢時找不到結果；翻頁後又失效；相同查詢時好時壞。',
     # 2026-11-25 維護者修改：使用者 2026-11-25 決定分號規則改成「自己寫的內文不用分號，重寫整句」，不再建議拆成句號，提醒文字跟著改，預期改成新的寫法。
     'hit': [('punct.semicolon', '查詢時找不到結果'), ('_out', '重寫整句')],
     'miss': [],
     'why': 'SKILL.md：敘事列舉應用逗號串接或重寫，不能直接切碎。'},
    {'name': 'v130_引文分號保留',
     'ext': 'md',
     'text': '受訪者表示：「一台設備未設密碼，任何人都能操作；另一台設備未接電源，無法啟動。」',
     'hit': [],
     'miss': [('punct.semicolon', '')],
     'why': 'SKILL.md 第四節明定引文分號照原文；推論檢查也不應建議更改引文中的分號（推論）。'},
]

CLI_CASES = [
    # ---------- v1.3.0（2026-11-25）----------
    {'name': 'v130_CLI多檔逐檔與合計',
     'files': {'cover.html': '<html><body><p>打印機已送修。</p></body></html>', 'body.md': 'TBD'},
     'args': ['cover.html', 'body.md'],
     'hit': ['cover.html', 'body.md', '合計', '打印機', 'TBD'],
     'miss': ['Traceback']},
    {'name': 'v130_CLI資料夾四副檔名不遞迴',
     'files': {'a.htm': '<html><body><p>攝像頭已送修。</p></body></html>',
               'b.html': '<html><body><p>剪貼板已清空。</p></body></html>',
               'c.md': '賬號已停用。',
               'd.txt': '掃描儀已送修。',
               'skip.csv': 'oaicite',
               'nested/deep.md': 'turn0search0'},
     'args': ['.'],
     'hit': ['a.htm', 'b.html', 'c.md', 'd.txt', '合計', '攝像頭', '剪貼板', '賬號', '掃描儀'],
     'miss': ['skip.csv', 'deep.md', 'oaicite', 'turn0search0', 'Traceback']},
    {'name': 'v130_CLI單一目標source',
     'files': {'orig.md': '本次已盤點 61 台設備。', 'edited.md': '本次已盤點 67 台設備。'},
     'args': ['edited.md'],
     'source': 'orig.md',
     'hit': ['與原稿比對', '61', '67'],
     'miss': ['Traceback']},
    {'name': 'v130_CLI多檔搭配source要提示',
     'files': {'orig.md': '本次已盤點 71 台設備。', 'first.md': '本次已盤點 73 台設備。', 'second.txt': '本次已盤點 79 台設備。'},
     'args': ['first.md', 'second.txt'],
     'source': 'orig.md',
     # 2026-11-25 維護者修改：SKILL.md 補寫「一次給好幾個檔案時，--source 不能用，要逐一比對」，
     # 多個改寫稿對同一份原稿的情況少見，合計也沒有意義，所以改成檢查會提示、不會當掉。
     'hit': ['只能搭配一個'],
     'miss': ['Traceback'],
     'why': '原本推論為逐份比對；維護者決定多檔搭配 --source 只提示，見上方註解。'},
]


# ======== v1.4.0 第二輪（2026-12-16）========
# 2026-12-16 獨立測試題，只依第五十八項與第五十一項的規格與 SKILL.md 出題，沒有讀實作

CASES += [
    dict(
        name="01 Markdown 標題以問號結尾",
        ext="md",
        text=(
            "## 雨天照常開市？\n\n"
            "市集遇到小雨仍照常營業，若因大雨停辦，主辦單位會在當天清晨公告。\n"
        ),
        hit=[("ai.heading", "雨天照常開市？"), ("_first", "AI 腔 1（標題問句 1）")],
        miss=[],
        why="第五十八項規定，標題以全形問號結尾就要提醒，第一行要在 AI 腔下列出標題問句的總數。",
    ),
    dict(
        name="02 Markdown 標題含三種明列的口語問法，句尾都沒有問號",
        ext="md",
        text=(
            "# 圖書館整修公告\n\n"
            "## 整修期間會不會暫停外借\n\n"
            "一樓的借閱櫃檯照常開放，讀者仍可借書。\n\n"
            "## 還書箱是不是要移到側門\n\n"
            "施工圍籬會擋住原來的還書箱，館方會先把還書箱移到側門。\n\n"
            "## 閱覽室什麼時候重新開放\n\n"
            "館方會在工程驗收後公布開放日期。\n"
        ),
        hit=[
            ("ai.heading", "整修期間會不會暫停外借"),
            ("ai.heading", "還書箱是不是要移到側門"),
            ("ai.heading", "閱覽室什麼時候重新開放"),
            ("_first", "AI 腔 3（標題問句 3）"),
        ],
        miss=[],
        why="第五十八項明列「會不會」「是不是」「什麼時候」。這三個標題各含一種問法，沒有問號也要提醒。",
    ),
    dict(
        name="03 HTML 標題的問號在行內標籤裡，次標題只有口語問法",
        ext="html",
        text=(
            '<body>\n<h2 id="signup"><span>如何報名？</span></h2>\n'
            "<p>請在報名表填妥姓名和聯絡電話，並選擇上課時段。</p>\n"
            "<h3>送出表單是不是就能上課</h3>\n"
            "<p>每班名額有限，收到錄取通知後才能到班上課。</p>\n</body>\n"
        ),
        hit=[
            ("ai.heading", "如何報名？"),
            ("ai.heading", "送出表單是不是就能上課"),
            ("_first", "AI 腔 2（標題問句 2）"),
        ],
        miss=[],
        why="〈檢查方式〉以可見文字為準。第一個標題以問號結尾，第二個含「是不是」，兩者都符合第五十八項。",
    ),
    dict(
        name="04 Markdown 表頭中間一格以問號結尾",
        ext="md",
        text=(
            "## 器材借用辦法\n\n"
            "所有器材都要在閉館前歸還，借用球拍的人可以在還拍時領回押金。\n\n"
            "| 器材 | 須付押金？ | 歸還地點 |\n"
            "|---|---|---|\n"
            "| 球拍 | 是 | 一樓櫃檯 |\n"
            "| 跳繩 | 否 | 二樓櫃檯 |\n"
        ),
        hit=[("ai.heading", "須付押金？")],
        miss=[],
        why="分隔列正上方是表頭。第二格以問號結尾，即使右邊還有一欄，也要提醒。",
    ),
    dict(
        name="05 Markdown 標題和表頭的提醒合計",
        ext="md",
        text=(
            "## 團體參觀是不是要預約？\n\n"
            "團體參觀須事先預約，各展區開放登記的時間不同。\n\n"
            "| 展區 | 什麼時候開放登記 |\n"
            "|---|---|\n"
            "| 常設展 | 參觀日前一個月 |\n"
            "| 特展 | 開展前一週 |\n"
        ),
        hit=[
            ("ai.heading", "團體參觀是不是要預約？"),
            ("ai.heading", "什麼時候開放登記"),
            ("_first", "AI 腔 2（標題問句 2）"),
        ],
        miss=[],
        why="推論。第五十八項未明定同一標題符合兩個條件時怎麼計數。預期「是不是」和問號只計一次，加上表頭的「什麼時候」，總共兩次。",
    ),
    dict(
        name="06 Markdown 訪談表的提問都在分隔列下方",
        ext="md",
        text=(
            "## 訪談大綱\n\n"
            "訪員先請受訪者回想最近一次搭車的經驗，再依搭車時段提問。\n\n"
            "| 時段 | 訪談問題 |\n"
            "|---|---|\n"
            "| 清晨 | 您平常什麼時候出門？ |\n"
            "| 深夜 | 您會不會擔心趕不上末班車？ |\n"
        ),
        hit=[],
        miss=[("ai.heading", "")],
        why="第五十八項只檢查緊接在分隔列上方的表頭，分隔列下方的訪談問題都是表格內容。",
    ),
    dict(
        name="07 HTML 表格沒有 thead，th 仍是表頭",
        ext="html",
        text=(
            "<body>\n<h2>課前準備</h2>\n"
            "<p>請學員依選修的課程準備材料，工具由教室提供。</p>\n"
            "<table>\n"
            '<tr><th scope="col">課程</th><th scope="col">須自備材料？</th></tr>\n'
            "<tr><td>版畫</td><td>是</td></tr>\n"
            "<tr><td>陶藝</td><td>否</td></tr>\n"
            "</table>\n</body>\n"
        ),
        hit=[("ai.heading", "須自備材料？")],
        miss=[],
        why="第五十八項把 th 列為表頭，即使外層沒有 thead，儲存格末尾的問號也要觸發提醒。",
    ),
    dict(
        name="08 HTML 的 thead 裡用 td 寫表頭",
        ext="html",
        text=(
            "<body>\n<h2>退費時程</h2>\n"
            "<p>主辦單位會依原付款方式退款，入帳日以銀行的紀錄為準。</p>\n"
            "<table>\n"
            "<thead><tr><td>付款方式</td><td>退款什麼時候入帳</td></tr></thead>\n"
            "<tbody><tr><td>轉帳</td><td>核准後 3 個工作天內</td></tr></tbody>\n"
            "</table>\n</body>\n"
        ),
        hit=[("ai.heading", "退款什麼時候入帳")],
        miss=[],
        why="第五十八項把 thead 裡的儲存格都列為表頭。這格雖然用 td，仍要提醒其中的「什麼時候」。",
    ),
    dict(
        name="09 HTML 說明性標題下的內文和表格內容含問句",
        ext="html",
        text=(
            "<body>\n<h1>安裝</h1>\n"
            "<p>電腦裡還有舊版，會不會影響安裝？</p>\n"
            "<table>\n"
            "<thead><tr><th>使用者提問</th><th>處理方式</th></tr></thead>\n"
            "<tbody>\n"
            "<tr><td>舊版是不是得先移除？</td><td>請直接安裝新版。</td></tr>\n"
            "<tr><td>更新會不會刪除設定？</td><td>新版會保留原有設定。</td></tr>\n"
            "</tbody>\n</table>\n</body>\n"
        ),
        hit=[],
        miss=[("ai.heading", "")],
        why="第二節允許用「安裝」說明主題。段落和 tbody 裡的普通資料格即使含有問句，也不屬於標題或表頭。",
    ),
    dict(
        name="10 報告慣用的名詞式標題與內文問句",
        ext="md",
        text=(
            "# 夜間公車試辦報告\n\n"
            "## 研究背景\n\n"
            "末班車開走後，晚下班的居民要怎麼回家？\n\n"
            "## 研究動機與目的\n\n"
            "為了評估延後收班的需求，調查員訪問了車站附近的夜班工作者。\n\n"
            "## 結論與未來展望\n\n"
            "受訪者多半希望延後末班車的發車時間，試辦期間將逐日記錄各站的上車人數。\n"
        ),
        hit=[],
        miss=[("ai.heading", "")],
        why="第二節明列這三個章節標題都可以保留。研究背景下的問句是內文，即使整段以問號結尾也不提醒。",
    ),
    dict(
        name="11 讀書會標題引用書名、篇名和訪談原話",
        ext="md",
        text=(
            "# 鐵道讀書會紀錄\n\n"
            "## 《火車什麼時候來？》導讀\n\n"
            "作者從候車室的老照片談起，記下小鎮居民通勤的經歷。\n\n"
            "## 〈小站會不會消失？〉選讀\n\n"
            "這篇文章收錄了幾位站務員在車站裁撤前的訪談。\n\n"
            "## 「旅客總問我『這裡是不是終點站？』」\n\n"
            "老站長回憶，當年不少旅客把折返站當成了終點站。\n"
        ),
        hit=[],
        miss=[("ai.heading", "")],
        why="第二節要求保留引用的標題。依〈檢查方式〉，書名號、篇名號與內外層引號中的原文都不列入檢查。",
    ),
    dict(
        name="12 HTML 引號裡的問句和引號外的問句",
        ext="html",
        text=(
            "<body>\n<h2>「渡船會不會停駛？」的訪談紀錄</h2>\n"
            "<p>幾位居民提到，遇上濃霧時，他們常在碼頭等不到船。</p>\n"
            "<h2>「停航通知」什麼時候張貼</h2>\n"
            "<p>船長決定停航後，值班人員會立刻在售票口張貼通知。</p>\n</body>\n"
        ),
        hit=[("ai.heading", "什麼時候張貼"), ("_first", "AI 腔 1（標題問句 1）")],
        miss=[("ai.heading", "渡船會不會停駛")],
        why="〈檢查方式〉只排除引號內的文字。第一個標題的問句全在引號內，第二個標題的「什麼時候」在引號外。",
    ),
    dict(
        name="13 Markdown 檔頭、引用區塊和程式碼裡的標題",
        ext="md",
        text=(
            "---\n"
            "excerpt: |\n"
            "  ## 展覽什麼時候開幕？\n"
            "---\n\n"
            "# 展覽手冊編輯說明\n\n"
            "下方引述初稿的標題，供編輯核對原文。\n\n"
            "> ## 展期會不會延長？\n\n"
            "排版人員可以用這段範例預覽標題與表格的間距。\n\n"
            "```markdown\n"
            "## 入場是不是要買票？\n\n"
            "| 身分 | 須購票？ |\n"
            "|---|---|\n"
            "| 成人 | 是 |\n"
            "```\n"
        ),
        hit=[],
        miss=[("ai.heading", "")],
        why="〈檢查方式〉排除 YAML 檔頭、Markdown 引用區塊和程式碼區塊，區塊裡的標題與表頭都不提醒。",
    ),
    dict(
        name="14 HTML 目錄、等寬字區塊、引文和程式碼裡的問句",
        ext="html",
        text=(
            "<body>\n"
            '<nav><h2>從哪裡開始？</h2></nav>\n'
            '<aside class="chapter-toc"><h3>誰可以借書？</h3></aside>\n'
            '<div id="mobile-toc"><h3>借閱證什麼時候到期</h3></div>\n'
            "<main>\n<h1>借閱指南排版範例</h1>\n"
            "<p>編輯可對照原稿與下方的排版範例，檢查不同版面上的標題是否完整。</p>\n"
            "<blockquote><h2>借書是不是要帶證件？</h2></blockquote>\n"
            '<section class="mono-sample"><h2>逾期會不會停權</h2></section>\n'
            '<div id="sample-mono"><h3>借閱證可以轉借？</h3></div>\n'
            "<h2><code>預約通知什麼時候寄出？</code></h2>\n"
            "</main>\n</body>\n"
        ),
        hit=[],
        miss=[("ai.heading", "")],
        why="〈檢查方式〉排除 nav、blockquote、程式碼，以及 class 或 id 含 toc 或 mono 的元素，包含其中的標題。",
    ),
    dict(
        name="15 常見問題章節以問句作為各題標題",
        ext="md",
        text=(
            "# 常見問題（FAQ）\n\n"
            "## 借閱證遺失了怎麼辦？\n\n"
            "請先打電話到服務台掛失，再攜帶身分證明文件到館補辦。\n\n"
            "## 補發新證會不會收費？\n\n"
            "第一次補發免收工本費，第二次起每張收費 50 元。\n"
        ),
        hit=[],
        miss=[("ai.heading", "")],
        why="推論。第二節允許常見問題使用問句，但未說明腳本如何辨識這類章節。章名已寫明「常見問題（FAQ）」，預期各題都不提醒。",
    ),
    dict(
        name="16 沒有問號的「能不能」",
        ext="md",
        text=(
            "## 預約後能不能改期\n\n"
            "如需更改參觀日期，請在原訂日期前兩天聯絡服務台。\n"
        ),
        hit=[("ai.heading", "預約後能不能改期")],
        miss=[],
        why="推論。「能不能」和第五十八項列出的「會不會」一樣，都是口語常用的正反問法，沒有問號也應提醒。",
    ),
    dict(
        name="17 操作說明用「如何」引出做法，沒有問號",
        ext="html",
        text=(
            "<body>\n<h2>如何報名</h2>\n"
            "<p>請在報名表填妥姓名和聯絡電話，並選擇上課時段。</p>\n</body>\n"
        ),
        hit=[],
        miss=[("ai.heading", "")],
        why="推論。「如何」可用於書面語，這裡用來說明報名方式，沒有句尾問號時不把它當成口語問法。",
    ),
    dict(
        name="18 同一件事連寫三個短句，提醒須說明合併的條件",
        ext="md",
        text="書庫的天花板開始漏水。水滴落在靠窗的書架上。最上層的書全都濕透了。\n",
        # 2026-12-16 實作者調整：範圍文字寫在這一類提醒的標題列，不在每一則提醒裡，
        # 所以改成比對整份輸出（_out）。規格只寫「提醒文字補上」，沒說放哪裡。
        hit=[("rhythm.short_run", ""), ("_out", "講同一件事時才需要合併")],
        miss=[],
        why="第五十一項保留連續短句的判斷。三句都在講書庫漏水，句中都沒有逗號，提醒文字須明列合併的適用範圍。",
    ),
    dict(
        name="19 中間一句有逗號，前後各只有兩個連續短句",
        ext="md",
        text=(
            "書庫的天花板開始漏水。水滴落在靠窗的書架上。"
            "館員發現漏水，立刻把書搬到別處。"
            "水電師傅當天就來了。漏水的管線在傍晚修好了。\n"
        ),
        hit=[],
        miss=[("rhythm.short_run", "")],
        why="第三句有逗號，前後各只有兩個短句，未達第一節所說的連續三句以上沒有逗號的條件。",
    ),
    dict(
        name="20 三則不同事項連寫，提醒仍須保留合併條件",
        ext="html",
        text=(
            "<body>\n<h2>本週校務公告</h2>\n"
            "<p>學校操場週一暫停開放。午餐費請在週三前繳清。合唱團週五在禮堂演出。</p>\n"
            "</body>\n"
        ),
        # 2026-12-16 實作者調整：範圍文字寫在這一類提醒的標題列，不在每一則提醒裡，
        # 所以改成比對整份輸出（_out）。規格只寫「提醒文字補上」，沒說放哪裡。
        hit=[("rhythm.short_run", ""), ("_out", "講同一件事時才需要合併")],
        miss=[],
        why="推論。第五十一項說判斷方式不變，未說明腳本是否辨識主題。預期仍會提醒三個連續短句，由作者判斷這三件事可以分開寫。",
    ),
]
