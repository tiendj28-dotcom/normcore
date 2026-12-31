### Normcore

Normcore app

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench install-app normcore
```

### Nhận dạng chữ cho PDF quét

Thư viện văn bản cần ba gói hệ thống để đọc PDF quét (không có lớp chữ). Thiếu gói thì PDF quét báo lỗi khi lập chỉ mục; PDF có lớp chữ và DOCX vẫn dùng được.

```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr tesseract-ocr-vie poppler-utils
tesseract --list-langs   # phải có dòng "vie"
```

Cài xong thì khởi động lại các tiến trình web và worker của bench, rồi lập lại chỉ mục văn bản bị lỗi.

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/normcore
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

Proprietary
