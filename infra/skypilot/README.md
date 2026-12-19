# ReStep KB11 trên AWS bằng SkyPilot

Một job SkyPilot chạy toàn bộ KB11 trên một EC2 x86_64 On-Demand. Cấu hình đề xuất dùng `c7i.2xlarge` tại Singapore (`ap-southeast-1`), 100 GiB EBS, hai worker chấm và `openai/gpt-4o` qua OpenRouter. Các giá trị này là mặc định của thiết kế và có thể chỉnh trước khi chạy.

EC2 tải SWE-Refactor v4, kiểm tra checksum, cài JDK/Maven và clone các dự án Java bằng script của repo. Job chỉ gửi đề cho OpenRouter sau khi `kiem-tra` đạt 7/7. Sau 400 đề đợt 1, job sinh C2 và chỉ gọi model đợt 2 nếu có đề phát sinh. Cuối cùng job build, chấm và sinh bảng so sánh.

SkyPilot mount bucket S3 đã có sẵn. Job chép checkpoint sau từng đợt, sau khi sinh C2 và khi shell thoát. Trạng thái `SUCCESS` được ghi sau khi chấm, so sánh và sao chép artifact thành công. EC2 tự **stop** sau 5 phút không còn job đang chạy hoặc chờ. EBS vẫn còn để phục hồi nếu sao chép lỗi, và EBS còn phát sinh phí lưu trữ cho tới khi xóa cluster. Bucket tồn tại độc lập với EC2.

## Chuẩn bị cho lần chạy sau

- SkyPilot có AWS support và tài khoản/profile đủ quyền tạo, dừng và dọn tài nguyên EC2. Bucket S3 riêng tư cần tồn tại trước khi chạy. Danh tính AWS dùng cho SkyPilot cần đủ quyền mount bucket và đọc, ghi kết quả ở `kb11/`.
- Sử dụng `OPENROUTER_API_KEY` từ shell. Launcher chuyển nó bằng `--secret` và chỉ đóng gói các file cần cho KB11. Nếu dùng một provider cụ thể, đặt `KB11_PROVIDER` giống nhau khi chạy tiếp.
- Chọn một run ID mới cho mỗi lượt độc lập. Một cặp bucket/run ID chỉ nên có một job ghi tại một thời điểm. Dùng lại ID để tiếp tục lượt cũ với cùng gói đề, model, endpoint và provider.

## Khởi chạy khi đã sẵn sàng

Từ thư mục gốc của repo, thay `my-restep-results` bằng tên bucket thực tế:

```bash
set -a
source ./.env
set +a

bash infra/skypilot/launch-kb11.sh my-restep-results gpt4o-001
```

Launcher chạy tách khỏi terminal sau khi gửi job. Có thể truyền thêm tùy chọn SkyPilot, ví dụ `--env KB11_WORKERS=4`. Chi phí EC2, EBS và S3 được tính riêng với OpenRouter.

Để thử hai bài trước, dùng run ID riêng:

```bash
KB11_SMOKE_IDS=019,162 bash infra/skypilot/launch-kb11.sh my-restep-results gpt4o-smoke-001
```

Dùng `KB11_SMOKE_IDS=019` để thử một bài. Hai nhánh A+ và C đều được gửi, cùng với đề C2 nếu phát sinh. EC2 vẫn chuẩn bị benchmark và chạy kiểm tra 7/7. Lượt thử ghi `results.jsonl` và các câu trả lời, còn bảng `SO_SANH.md` chỉ được tạo cho lượt đủ 200 bài.

## Chạy tiếp `gpt4o-full-001` sang thư mục mới

Sau khi nạp `OPENROUTER_API_KEY` như trên, chạy từ gốc repo.

```bash
KB11_RESUME_ONLY=1 KB11_SOURCE_RUN_ID=gpt4o-full-001 \
  bash infra/skypilot/launch-kb11.sh my-restep-results gpt4o-full-resume-001 --env KB11_WORKERS=4
```

Job dùng `kb11-resume.yaml`, đọc 400 câu trả lời đợt 1 từ `kb11/gpt4o-full-001/` và ghi kết quả vào `kb11/gpt4o-full-resume-001/`. Khi đề tái tạo bị lệch, grader thử lại cách xếp hạng cũ và kiểm tra đề khớp nguyên văn trước khi đọc đáp án. Job chỉ gửi các đề C2 còn thiếu đáp án, rồi chấm các bản ghi còn thiếu. Dùng lại cùng lệnh để tiếp tục checkpoint mới.

## Theo dõi và tải kết quả

```bash
sky logs kb11-gpt4o-001
sky status
aws s3 cp s3://my-restep-results/kb11/gpt4o-001/status -
aws s3 sync s3://my-restep-results/kb11/gpt4o-001/ ./kb11-gpt4o-001/
```

Kết quả gồm `SO_SANH.md`, `results.jsonl`, `THONG_TIN_MODEL.txt`, `tra_loi.zip` và `run.log`. Các thư mục `tra_loi/` và `de_bai/C2/` giữ checkpoint để chạy tiếp.

- `FAILED` cho biết job thoát lỗi và đã lưu phần kết quả còn lại. Chạy lại lệnh launch với cùng run ID để tiếp tục. Các câu trả lời và bản ghi hợp lệ đã lưu sẽ được bỏ qua.
- Nếu trạng thái còn `RUNNING` dù job đã kết thúc, kiểm tra log SkyPilot. Khi lỗi sao chép, dữ liệu vẫn có thể nằm trên EBS tại `~/.cache/restep-kb11/<run-id>/` và `~/sky_workdir/restep_work/runs/kb11_<run-id>/`. Nếu EC2 mất đột ngột, S3 giữ tới checkpoint đã sao chép gần nhất.
- Nếu EC2 tải Zenodo bị HTTP 403, tải [SWE-Refactor v4](https://zenodo.org/records/23194601/files/SWE-Refactor.zip) từ máy có quyền truy cập. Kiểm tra MD5 khớp `1490e8c840c52a26355d701831f32baf`, rồi chạy `aws s3 cp SWE-Refactor.zip s3://my-restep-results/datasets/SWE-Refactor-v4.zip` với tên bucket thực tế. Launch lại cùng run ID và cùng cấu hình. Job ưu tiên ZIP trên S3 và kiểm tra lại checksum trước khi giải nén.
- Nếu lỗi xảy ra trước khi job được gửi, kiểm tra `sky status` vì cơ chế autostop có thể chưa được cài. Có thể dừng thủ công bằng `sky stop kb11-gpt4o-001`. Sau khi đã xác nhận kết quả trên S3 và không cần EBS nữa, `sky down kb11-gpt4o-001` gỡ cluster.


(
  set -e
  BUCKET='my-restep-results'

  set -a
  source ./.env
  set +a

  curl -fL -o SWE-Refactor.zip \
    https://zenodo.org/records/23194601/files/SWE-Refactor.zip

  echo '1490e8c840c52a26355d701831f32baf  SWE-Refactor.zip' | md5 -r > /dev/null
  test "$(md5 -q SWE-Refactor.zip)" = '1490e8c840c52a26355d701831f32baf'

  aws s3 cp SWE-Refactor.zip "s3://$BUCKET/datasets/SWE-Refactor-v4.zip"

  KB11_SMOKE_IDS=019,162 bash infra/skypilot/launch-kb11.sh \
    "$BUCKET" gpt4o-smoke-001
)


set -a
source ./.env
set +a

BUCKET='my-restep-results'

KB11_SMOKE_IDS= bash infra/skypilot/launch-kb11.sh \
  "$BUCKET" gpt4o-full-001 \
  --env KB11_WORKERS=4
