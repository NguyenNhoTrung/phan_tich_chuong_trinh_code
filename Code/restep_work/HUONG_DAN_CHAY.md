# Hướng dẫn chạy, build và so sánh một model khác trên đề bài refactoring Java

Mỗi file trong `de_bai/` là một đề bài độc lập. Gửi từng đề bài cho model, lưu nguyên văn câu trả lời vào `tra_loi/`.
Sau đó tự build, chấm và lập bảng so với gpt-4o-mini.

Việc được giao chỉ xong khi có đủ các điều kiện ở mục 10. Nộp câu trả lời mà chưa build thì chưa tính là xong.

| Bước | Việc | Mục |
|---|---|---|
| 1 | Chuẩn bị máy build và chạy `kiem-tra` | 7 |
| 2 | Chạy 400 đề đợt 1 | 3 đến 6 |
| 3 | Tạo và chạy đề đợt 2 của nhánh C | 8 |
| 4 | Build, chấm, lập bảng so sánh | 9 |
| 5 | Nộp kết quả | 10 |

Yêu cầu build dành cho người chạy. Không thêm yêu cầu này vào đề bài gửi cho model: gpt-4o-mini đã trả lời đúng các đề
này, nên đổi đề thì không so sánh được nữa.

Gói này gồm 200 bài, mỗi bài 2 đề (A+ và C), tổng 400 đề. Số thứ tự không liên tục (001, 002, 004...) vì lấy từ bộ
431 bài. Giữ nguyên số để chấm được.

## 1. Trong folder có gì

| Đường dẫn | Nội dung |
|---|---|
| `de_bai/A+/<số>.txt` | Nhánh A+: model tự viết mã (200 đề) |
| `de_bai/C/<số>.txt` | Nhánh C: 183 đề chọn lớp đích, trả JSON; 17 đề tự viết mã |
| `de_bai/C/SYSTEM.txt` | System prompt cho các đề C cần JSON. Đây không phải đề bài |
| `danh_sach.csv` | Danh sách đề: `so, nhanh, loai, de_bai, tra_loi, json_mode` |
| `tra_loi/A+/`, `tra_loi/C/` | Nơi lưu câu trả lời |
| `chay.py` | Script gửi đề cho model và lưu câu trả lời, xem mục 6 |
| `cham_diem/` | Script build, chấm, so sánh và bảng nối số thứ tự với bài. Không đưa folder này cho model |

## 2. Phạm vi

Chạy đủ 400 đề trong `danh_sach.csv`, cộng các đề đợt 2 ở mục 8. Bài nào cũng phải có cả A+ và C, bằng cùng một model, vì kết quả được so theo
từng cặp.

## 3. Cách gửi một đề bài

| | `json_mode = khong` | `json_mode = co` |
|---|---|---|
| System prompt | không đặt | nguyên văn `de_bai/C/SYSTEM.txt` |
| Tin nhắn người dùng | nguyên văn file đề bài | nguyên văn file đề bài |
| Chế độ JSON (`response_format: json_object`) | tắt | bật, nếu model hỗ trợ |

Cấu hình gpt-4o-mini đã dùng, nên đặt giống nếu model cho phép: `temperature = 0`, `seed = 7`, `max_tokens = 4096`.

Đề A+ dài: trung vị khoảng 67 nghìn ký tự, dài nhất khoảng 129 nghìn ký tự. Model cần context khoảng 64 nghìn token
trở lên.

## 4. Quy tắc để kết quả so sánh được

1. Mỗi đề bài là một hội thoại mới, hỏi một lần, lấy câu trả lời đầu tiên.
2. Không thêm, bớt, dịch hay tóm tắt đề bài.
3. Tắt tìm web, đọc file và chạy mã. Đề bài có tên package và đường dẫn file, nên model có web có thể tìm ra lời giải
   gốc trên GitHub.
4. Không đổi model hay cấu hình giữa chừng.

## 5. Lưu câu trả lời

- Lưu vào đúng đường dẫn ở cột `tra_loi`, ví dụ `tra_loi/A+/001.txt`, mã hóa UTF-8.
- Lưu nguyên văn, không sửa. Đề cần JSON thì file chỉ nên chứa đối tượng JSON.
- `No need to refactor.` là câu trả lời hợp lệ (khi chấm tính là không đạt). Giữ nguyên, không hỏi lại.
- Lỗi mạng hoặc quá giới hạn tốc độ thì gửi lại. Nếu vẫn lỗi, đừng tạo file; ghi số bài, nhánh và lỗi vào
  `tra_loi/loi.csv`.
- Ghi vào `tra_loi/THONG_TIN_MODEL.txt`: tên và phiên bản model, nơi chạy, cấu hình, ngày chạy, những chỗ làm khác
  hướng dẫn này.

## 6. Chạy bằng `chay.py`

`chay.py` đã có trong folder này và làm đúng mục 3 đến 5. Script dùng được với mọi dịch vụ có endpoint kiểu OpenAI, kể cả model
cục bộ (Ollama, vLLM). Chỉ cần Python 3.

```bash
cd de_bai_200_bai
export BASE_URL=https://openrouter.ai/api/v1
export MODEL=openai/gpt-4o-2024-08-06
export API_KEY=<key của bạn>
python3 chay.py --thu 3
python3 chay.py
```

- `--thu 3` chạy 3 đề đầu. Xem file trong `tra_loi/` rồi mới chạy đủ 400 đề.
- Bị ngắt thì chạy lại lệnh cũ, đề đã có câu trả lời được bỏ qua.
- Model báo lỗi vì không nhận tham số thì thêm `--bo seed`, `--bo temperature` hoặc `--bo response_format`. Bỏ nhiều tham số thì
  viết `--bo seed,temperature`.
- Model mở trên OpenRouter (ví dụ Llama) phải cố định một nơi phục vụ: thêm `--nha-cung-cap <tên>`. Dùng cùng tên cho cả hai đợt.
- Script ghi cấu hình, số token và nơi phục vụ vào `tra_loi/THONG_TIN_MODEL.txt`, ghi lỗi vào `tra_loi/loi.csv`.
- Không ghi API key vào file nào trong folder này, vì folder sẽ được nộp lên repo.
- Với Ollama, phải tự tăng context (`num_ctx`), nếu không đề dài sẽ bị cắt mà không báo.

## 7. Chuẩn bị máy build

Làm bước này trước khi gọi model, để biết sớm máy có chấm được không.

1. Dùng máy Linux x64, vì lượt gpt-4o-mini được build trên Linux. Đặt repo ở đường dẫn không có dấu cách và không có dấu
   tiếng Việt.
2. Clone repo của nhóm, rồi chép script chấm vào `restep_work/`:

   ```bash
   cp <GOI>/cham_diem/* restep_work/
   ```

   `<GOI>` là đường dẫn tới folder `de_bai_200_bai` này. Các lệnh từ đây trở đi chạy từ thư mục gốc của repo.
3. Cài JDK 8, 11, 17, 21, Maven và clone 18 dự án Java:

   ```bash
   bash restep_work/setup_linux.sh
   ```

4. Tải dữ liệu SWE-Refactor v4 từ Zenodo: https://zenodo.org/records/23194601 (file `SWE-Refactor.zip`, 233 MB, giải nén
   khoảng 2 GB). File này có sẵn RefactoringMiner.

   ```bash
   curl -L -o SWE-Refactor.zip https://zenodo.org/records/23194601/files/SWE-Refactor.zip
   echo "1490e8c840c52a26355d701831f32baf  SWE-Refactor.zip" | md5sum -c
   mkdir -p data
   unzip -q SWE-Refactor.zip -x "__MACOSX/*" -d data
   mv data/SWE-Refactor data/SWE-Refactor_paper
   ```

   Lệnh `md5sum` phải báo `OK`. Dùng đúng v4, vì các bản khác trên Zenodo có nội dung khác. Nếu để dữ liệu ở chỗ khác, ghi
   đường dẫn vào biến `SWEREF_PAPER` trong file `.env`.
5. Kiểm tra máy:

   ```bash
   python3 restep_work/kb11_cham.py kiem-tra
   ```

Lệnh này build lại 7 lời giải của gpt-4o-mini đã đạt ở lượt gốc. Cả 7 phải đạt. Nếu có lời giải hỏng thì máy đang cho kết quả
khác lượt gốc: sửa môi trường rồi chạy lại, chưa chấm model mới.

## 8. Đợt 2 của nhánh C

Ở nhánh C, model chọn lớp đích rồi công cụ của nhóm chuyển method. Bài nào công cụ không chuyển được thì model phải tự viết mã
bằng một đề khác. Đề này phụ thuộc câu trả lời đợt 1, nên mỗi model có số đề khác nhau: gpt-4o-mini dùng đường này ở 35 trên
200 bài, tính cả 17 đề tự viết mã đã có ở đợt 1.

1. Khi đã có đủ câu trả lời trong `tra_loi/C/`, tạo đề:

   ```bash
   python3 restep_work/kb11_cham.py dot2 --goi <GOI>
   ```

2. Gửi từng file trong `de_bai/C2/` cho cùng model, cùng cấu hình. Không đặt system prompt, tắt chế độ JSON. Lưu câu trả lời vào
   `tra_loi/C2/<số>.txt`. Nếu dùng `chay.py`, giữ các biến và tùy chọn của đợt 1 rồi chạy trong folder `de_bai_200_bai`:

   ```bash
   python3 chay.py --dot2
   ```

Thiếu đợt 2 thì lệnh chấm báo thiếu câu trả lời và chưa cho kết quả cuối.

## 9. Build, chấm và so sánh

```bash
python3 restep_work/kb11_cham.py cham    --goi <GOI> --ten <model> --workers 2
python3 restep_work/kb11_cham.py so-sanh --ten <model>
```

`<model>` là tên ngắn, ví dụ `gpt4o` hoặc `llama70b`. Dùng một tên cho cả hai lệnh.

- Một bài đạt khi RefactoringMiner nhận ra đúng loại refactoring và lệnh build của benchmark chạy qua. Phần lớn dự án chạy cả
  test trong lệnh build; guava build với `-DskipTests`.
- Lượt gpt-4o-mini tốn khoảng 16 giờ build cộng dồn cho 400 bản ghi này. Với `--workers 2`, dự trù khoảng 8 giờ. Máy mạnh thì tăng
  `--workers`. Máy quá tải sinh lỗi hạ tầng, khi đó giảm xuống.
- Bị ngắt thì chạy lại đúng lệnh cũ. Bản ghi đã xong được bỏ qua.
- Lỗi hạ tầng (mạng, khóa file, JVM chết) được chạy lại tối đa 3 lần trong một lệnh. Lệnh còn báo lỗi hạ tầng thì sửa máy rồi
  chạy lại. Không ghi các bài này là model làm sai.
- Không sửa câu trả lời để bài build được. Build hỏng do mã của model là kết quả hợp lệ.
- junit5, pmd và checkstyle chiếm 62 trên 200 bài. Ở ba dự án này, gpt-4o-mini không đạt bài nào và lời giải của
  developer cũng không đạt bài nào. Vẫn chấm đủ 200 bài.

Lệnh `so-sanh` ghi bảng vào `restep_work/runs/kb11_<model>/SO_SANH.md`. Bảng có số bài đạt của A+ và C, số bài C thắng và thua A+,
p của kiểm định McNemar, cạnh số của gpt-4o-mini trên cùng các bài. Nếu bảng ghi "CHƯA ĐỦ" thì chưa được dùng để kết luận.

## 10. Khi nào xong và nộp gì

Đã xong khi đủ cả bốn điều:

1. `kiem-tra` báo 7/7 đạt.
2. Có đủ 400 câu trả lời đợt 1 và mọi câu trả lời đợt 2.
3. Lệnh `cham` báo `Đã xong 400/400` khi chạy lại, không còn lỗi hạ tầng.
4. `SO_SANH.md` không có dòng "CHƯA ĐỦ".

Nộp các file sau bằng một nhánh riêng trong repo, kèm pull request:

| File | Nội dung |
|---|---|
| `restep_work/runs/kb11_<model>/results.jsonl` | Kết quả từng bài |
| `restep_work/runs/kb11_<model>/SO_SANH.md` | Bảng so sánh |
| `restep_work/runs/kb11_<model>/THONG_TIN_MODEL.txt` | Thông tin model, lệnh `cham` tự chép từ `tra_loi/` |
| `restep_work/runs/kb11_<model>/tra_loi.zip` | Toàn bộ folder `tra_loi/`, để người khác chấm lại được |

Ghi trong mô tả pull request: hệ điều hành của máy build, giá trị `--workers`, kết quả `kiem-tra` và tổng tiền API.
