# 服務公告：Oxbarrow Payments v1 API 停用

Oxbarrow Payments 將於 2031 年 9 月 30 日停用公開 API 第 1 版（v1），該日之後送往 v1 端點（endpoint）的請求將回傳 HTTP 410。第 2 版（v2）自 2030 年 1 月起已開放使用，提供相同的核心功能，但驗證方式改為使用 OAuth 2.0 權杖（token），取代原本的靜態 API 金鑰（API key）。

我們根據目前的流量估計，仍有約 1,900 個用戶端應用程式在呼叫 v1 端點，其中部分串接如果不修改程式碼，可能會無法運作。多數團隊預計需要 2 到 5 個工作天完成遷移，但實際時程可能因金鑰的儲存方式而有所不同。

我們預計在 2031 年 7 月 1 日與 9 月 1 日寄送提醒信件。v2 的速率限制（rate limit）維持在每個權杖每分鐘 600 次請求。上述時程可能變動，任何更新都會公布在 <https://status.example.com/oxbarrow/v1-retirement>。如有疑問，可以提交支援工單（support ticket），並將類別設為 LL-MIGRATE。
