# E1: Aligned Success trên đầu ra đã công bố

official = cờ công bố (RM ∧ compile & test). aligned = quyết định khớp developer (Move: file + kiểu đích; Extract: Jaccard câu lệnh ≥ 0,8; Extract & Move: lớp đích + Jaccard). AS = official ∧ aligned. Đầu ra không theo định dạng 3 khối (RAG / multi-agent / agent trả cả lớp): lấy target_file_path cuối cùng agent gửi cho công cụ trong agentChatLog. `không đo được` = không có quyết định nào đọc được, hoặc loại chưa có metric (Inline: SiteMatch chưa cài) -> báo cáo riêng, không tính là không khớp.

## simple_gpt-4o-mini

| Loại | n | official | không đo được (trong đó official) | lấy từ log agent | aligned | **AS** | AS / official |
|---|---|---|---|---|---|---|---|
| Move Method | 204 | 42 | 12 (0) | 0 | 52 | **11** | 26% |
| Move And Rename Method | 17 | 1 | 2 (0) | 0 | 2 | **0** | 0% |
| Extract And Move Method | 129 | 33 | 15 (0) | 0 | 0 | **0** | 0% |
| Extract Method | 441 | 267 | 0 (0) | 0 | 42 | **31** | 12% |
| Inline Method | 71 | 55 | 71 (55) | 0 | 0 | **0** | 0% |
| Move And Inline Method | 14 | 0 | 14 (0) | 0 | 0 | **0** | - |
| **TẤT CẢ** | 876 | 398 | 114 (55) | 0 | 96 | **42** | 11% |

## simple_deepseek-chat

| Loại | n | official | không đo được (trong đó official) | lấy từ log agent | aligned | **AS** | AS / official |
|---|---|---|---|---|---|---|---|
| Move Method | 204 | 31 | 55 (0) | 0 | 43 | **5** | 16% |
| Move And Rename Method | 17 | 0 | 9 (0) | 0 | 1 | **0** | - |
| Extract And Move Method | 120 | 30 | 28 (4) | 0 | 1 | **0** | 0% |
| Extract Method | 441 | 302 | 0 (0) | 0 | 43 | **32** | 11% |
| Inline Method | 71 | 52 | 71 (52) | 0 | 0 | **0** | 0% |
| Move And Inline Method | 13 | 0 | 13 (0) | 0 | 0 | **0** | - |
| **TẤT CẢ** | 866 | 415 | 176 (56) | 0 | 88 | **37** | 9% |

## rag_gpt-4o-mini

| Loại | n | official | không đo được (trong đó official) | lấy từ log agent | aligned | **AS** | AS / official |
|---|---|---|---|---|---|---|---|
| Move Method | 146 | 21 | 18 (0) | 128 | 13 | **6** | 29% |
| Move And Rename Method | 16 | 4 | 0 (0) | 16 | 2 | **0** | 0% |
| Extract And Move Method | 133 | 42 | 16 (3) | 117 | 0 | **0** | 0% |
| Extract Method | 359 | 130 | 2 (0) | 0 | 22 | **11** | 8% |
| Inline Method | 35 | 9 | 35 (9) | 0 | 0 | **0** | 0% |
| Move And Inline Method | 13 | 2 | 4 (0) | 9 | 6 | **2** | 100% |
| **TẤT CẢ** | 702 | 208 | 75 (12) | 270 | 43 | **19** | 9% |

## ma_gpt-4o-mini

| Loại | n | official | không đo được (trong đó official) | lấy từ log agent | aligned | **AS** | AS / official |
|---|---|---|---|---|---|---|---|
| Move Method | 144 | 55 | 48 (13) | 96 | 12 | **10** | 18% |
| Move And Rename Method | 16 | 5 | 1 (1) | 15 | 2 | **1** | 20% |
| Extract And Move Method | 133 | 71 | 38 (31) | 95 | 0 | **0** | 0% |
| Extract Method | 357 | 187 | 1 (0) | 0 | 29 | **19** | 10% |
| Inline Method | 35 | 18 | 35 (18) | 0 | 0 | **0** | 0% |
| Move And Inline Method | 12 | 1 | 6 (0) | 6 | 2 | **0** | 0% |
| **TẤT CẢ** | 697 | 337 | 129 (63) | 212 | 45 | **30** | 9% |

## agent_gpt-4o

| Loại | n | official | không đo được (trong đó official) | lấy từ log agent | aligned | **AS** | AS / official |
|---|---|---|---|---|---|---|---|
| Move Method | 405 | 197 | 98 (24) | 307 | 53 | **32** | 16% |
| Move And Rename Method | 21 | 14 | 8 (4) | 13 | 1 | **1** | 7% |
| Extract And Move Method | 136 | 98 | 42 (22) | 94 | 0 | **0** | 0% |
| Extract Method | 441 | 307 | 17 (0) | 0 | 45 | **41** | 13% |
| Inline Method | 71 | 45 | 71 (45) | 0 | 0 | **0** | 0% |
| Move And Inline Method | 13 | 9 | 9 (5) | 4 | 1 | **1** | 11% |
| **TẤT CẢ** | 1087 | 670 | 245 (100) | 418 | 100 | **75** | 11% |

