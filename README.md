# ReStep: LLM thất bại ở quyết định hay ở thực thi khi refactoring?

Nhóm KHMT01 (mã 04KH), học phần IT5440 – Nguyên lý và kỹ thuật phân tích chương trình, Đại học Bách khoa Hà Nội.

Tên bài báo: *Decision or Execution? A Controlled Swap Study and Oracle Audit of LLM-Based Refactoring on SWE-Refactor*.

## Sản phẩm chính thức

| Sản phẩm | Đường dẫn |
|---|---|
| Bài báo tiếng Anh (PDF) | [`Paper/BaiBao_ReStep_arXiv.pdf`](Paper/BaiBao_ReStep_arXiv.pdf) (bản chính thức; bản nháp theo khuôn chưa gửi ở [`Paper/icsme2027/`](Paper/icsme2027/) và [`Paper/jss/`](Paper/jss/)) |
| Mã nguồn LaTeX | [`Paper/latex/`](Paper/latex/) |
| Báo cáo tiểu luận (PDF) | [`Report/TieuLuan_ReStep_KHMT01_IT5440.pdf`](Report/TieuLuan_ReStep_KHMT01_IT5440.pdf) |
| Slide bảo vệ | [`Presentation/ReStep_Bao_ve_KHMT01.pdf`](Presentation/ReStep_Bao_ve_KHMT01.pdf), [`.pptx`](Presentation/ReStep_Bao_ve_KHMT01.pptx) |
| Mã nguồn và công cụ | [`Code/`](Code/), [cài đặt](Code/INSTALL.md), [tái lập](Code/REPRODUCE.md) |
| Hồ sơ kiểm chứng & tập 271 bài | [`Evidence/README.md`](Evidence/README.md), [`Evidence/VERIFIABLE_271.txt`](Evidence/VERIFIABLE_271.txt) |
| Tài liệu nghiên cứu, đối chiếu tính mới | [`Reference/`](Reference/README.md), [`MATRIX_OF_NOVELTY.md`](Reference/MATRIX_OF_NOVELTY.md) |
| Đề xuất nghiên cứu tiếp theo | [`Research/README.md`](Research/README.md) |
| Trả lời góp ý của giảng viên | [`REVIEW_RESPONSE.md`](REVIEW_RESPONSE.md) |
| Đóng góp của thành viên, sử dụng AI | [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md), [`AI_USAGE.md`](AI_USAGE.md) |

`Archive/` chứa bản cũ và tài liệu quá trình. Không dùng số liệu trong đó.

## Đề tài

SWE-Refactor là benchmark gồm 1.099 refactoring Java mức method. Một lời giải được tính đạt khi RefactoringMiner nhận ra đúng loại refactoring và dự án vẫn build, test được. Nhóm hỏi hai câu: tiêu chí này thực sự chấp nhận điều gì, và LLM thất bại vì **chọn sai** (chuyển method sang lớp nào, tách đoạn nào) hay vì **viết mã sai**.

Để trả lời, nhóm hoán đổi người quyết định và người viết mã trên cùng một bài. ReStep là nhánh mà LLM chỉ xếp hạng ứng viên, còn một engine tất định viết mã.

## Kết quả chính

| Kết quả | Số liệu |
|---|---|
| Lời giải của chính developer qua được cổng chấm | 535/1.088 bài (49,2%) |
| Bài Move mà giao ước đầu ra không biểu diễn được lựa chọn của developer | 317/431 (74%) |
| Bài Move: thay LLM bằng engine ở khâu viết mã, cùng danh sách ứng viên | 18,1% lên 41,5% (+23,3 điểm %) |
| Bài Extract: cho LLM biết trước đoạn cần tách | 19,1% lên 33,1% (+14,1 điểm %) |
| ReStep so với simple prompt, toàn tập | 276 so với 116 bài |
| Tỷ lệ thành công của ReStep khớp quyết định của developer | 54/276 (19,6%) |

Giới hạn cần đọc kèm:

- 151/169 bài ReStep thắng simple prompt thuộc guava, dự án có lệnh build bỏ qua test. Ngoài guava, Best-of-N hơn ReStep 4,2 điểm %.
- Độ lớn của lợi ích trên Move dồn vào ít commit: +23,3 còn +2,2 điểm % khi bỏ năm commit góp nhiều nhất.
- Lợi ích của engine được đo trên 198 bài Move với bốn model (`gpt-4o-mini`, `GPT-4o`, `Llama 3.3 70B` và lượt thăm dò `Sonnet 5.5` tạo ngoài pipeline; chi tiết tại [`Evidence/DATA_AVAILABILITY.md`](Evidence/DATA_AVAILABILITY.md) mục 2): với Llama phần lớn chênh lệch rơi vào câu bộ chấm không đọc được (64/77 bài C thắng), còn với Sonnet 5.5 chưa xác nhận được lợi ích (+2,5 điểm %, p = 0,56).
- Engine Move có hai phản ví dụ làm đổi hành vi chương trình: nâng field không `final` và khởi tạo tĩnh của lớp đích (tiểu luận mục 4.6.3).

## Chạy thử trong một phút

```bash
git clone https://github.com/NguyenNhoTrung/phan_tich_chuong_trinh_code.git
cd phan_tich_chuong_trinh_code
bash Code/replay.sh
```

Lệnh này chỉ cần Python ≥ 3.10. Nó tính lại bốn báo cáo thống kê từ bản ghi từng bài và so với bản trong repo.

## Thành viên

| Họ tên | MSHV |
|---|---|
| Nguyễn Nho Trung (nhóm trưởng) | 20261235M |
| Nguyễn Nho Dũng | 20261236M |
| Lê Đình Quân | 20261225M |
| Dương Tiến Đạt | 20261265M |
| Nguyễn Thu Tươi | 20261230M |
| Nguyễn Phúc Nguyên | 20261222M |
| Phạm Duy Khánh | 20261087M |
