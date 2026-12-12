# Môi trường Python trên Windows PowerShell

FAQ dành cho người mới dùng `venv` và `pip` trên Windows. Các lệnh được viết cho PowerShell.

Nguồn chính thức

- [Python venv](https://docs.python.org/3/library/venv.html) và [Python trên Windows](https://docs.python.org/3/using/windows.html).
- [Python Packaging User Guide](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/) và [pip User Guide](https://pip.pypa.io/en/stable/user_guide/).
- [Cài dự án local](https://pip.pypa.io/en/stable/topics/local-project-installs/), [pip freeze](https://pip.pypa.io/en/stable/cli/pip_freeze/), [pip check](https://pip.pypa.io/en/stable/cli/pip_check/) và [ensurepip](https://docs.python.org/3/library/ensurepip.html).

## Môi trường ảo cách ly thư viện giữa các dự án thế nào?

Mỗi venv có thư mục cài gói riêng. Tạo một venv cho mỗi dự án để hai dự án có thể dùng các phiên bản thư viện khác nhau.

## Tạo thư mục môi trường ảo .venv

Mở PowerShell tại thư mục dự án rồi chạy `python -m venv .venv`. Lệnh dùng Python đang được terminal chọn và tạo Python dành cho dự án tại `.venv\Scripts\python.exe`.

## Chọn phiên bản Python để tạo venv

Dùng đường dẫn đến đúng Python đã cài. Ví dụ, chạy `& "C:\Python312\python.exe" -m venv .venv` nếu đó là vị trí Python 3.12 trên máy.

## Kích hoạt venv trong PowerShell

Từ thư mục dự án, chạy `.\.venv\Scripts\Activate.ps1`. PowerShell sẽ ưu tiên thư mục Scripts của venv trong cửa sổ hiện tại.

## Thoát môi trường ảo và khôi phục PATH

Gõ `deactivate` trong cửa sổ đã kích hoạt. Lệnh khôi phục thiết lập PATH của cửa sổ đó.

## Dùng Python của venv khi PowerShell chặn Activate.ps1

Gọi trực tiếp `.\.venv\Scripts\python.exe`, ví dụ `.\.venv\Scripts\python.exe -m pip list`. Cách này dùng đúng venv mà không cần chạy script kích hoạt.

## Xem đường dẫn Python đang chạy

Chạy `python -c "import sys; print(sys.executable)"`. Nếu đang dùng venv của dự án, đường dẫn sẽ trỏ vào thư mục Scripts của venv đó.

## Kiểm tra đang ở trong venv bằng sys.prefix

Chạy `python -c "import sys; print(sys.prefix != sys.base_prefix)"`. Kết quả True cho biết trình thông dịch đang chạy trong môi trường ảo.

## Gọi pip đúng trình thông dịch Python

Dùng `python -m pip` để gọi pip bằng đúng Python mà lệnh `python` đang trỏ tới. Chạy `python -m pip --version` để xem phiên bản pip và đường dẫn cài đặt của nó.

## Liệt kê mọi gói cùng phiên bản

Chạy `python -m pip list` để xem bảng gói đang cài và phiên bản trong môi trường đang dùng.

## Xem vị trí cài và thông tin của một gói

Chạy `python -m pip show requests` để xem thông tin của Requests. Trường Location cho biết thư mục cài gói.

## Cài các phụ thuộc từ requirements.txt

Khi đã chọn Python của dự án, chạy `python -m pip install -r requirements.txt`. Pip đọc danh sách yêu cầu trong tệp và cài các gói tương ứng.

## Xuất phiên bản gói ra tệp bằng pip freeze

Chạy `python -m pip freeze > requirements.txt` để ghi các gói đã cài theo định dạng requirements. Chạy trong đúng venv và dùng tên tệp khác nếu cần giữ tệp requirements đang có.

## Cài dự án local ở chế độ editable

Tại thư mục có cấu hình build của dự án, chạy `python -m pip install -e .`. Thay đổi mã Python thường có hiệu lực ngay, còn thay đổi metadata hoặc lệnh entry point có thể cần cài lại.

## Kiểm tra phụ thuộc bị thiếu hoặc xung đột phiên bản

Chạy `python -m pip check` để rà các yêu cầu phụ thuộc của gói đã cài. Nếu có lỗi, pip sẽ in gói thiếu hoặc phiên bản đang không tương thích.

## Gỡ một gói đã cài khỏi môi trường

Chạy `python -m pip uninstall requests` để gỡ gói Requests khỏi Python đang chọn. Đọc danh sách và xác nhận khi pip hỏi.

## Chuyển dự án sang máy khác và tạo lại venv

Chuyển mã nguồn cùng tệp khai báo phụ thuộc, chẳng hạn requirements.txt. Tạo venv mới ở máy đích rồi cài lại các gói vì venv cũ có thể chứa đường dẫn tuyệt đối của máy nguồn.

## Khôi phục pip khi Python báo No module named pip

Dùng đúng Python cần sửa rồi chạy `python -m ensurepip` nếu bản Python có module này. Lệnh cài pip từ thành phần đi kèm Python và không cần tải qua mạng.
