# Code Coverage Report

Ngày chạy: 20/12/2026.

Lệnh:

```text
python -m pytest --cov=app --cov-report=term-missing --cov-report=xml:docs/testing/reports/coverage.xml
```

Công cụ: pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0. Phạm vi đo là câu lệnh của package `app`.

| Chỉ số | Giá trị |
| --- | ---: |
| Tổng số test | 145 |
| Passed | 145 |
| Failed | 0 |
| Skipped | 0 |
| Thời gian | 601.36s |
| Câu lệnh đã chạy | 3945 / 5004 |
| Tỷ lệ độ phủ | 79% |

`coverage.xml` ghi `line-rate` 0.7884, tương ứng 3945/5004. Terminal làm tròn thành 79%.

File kết quả:

- [reports/pytest-cov.txt](reports/pytest-cov.txt)
- [reports/coverage.xml](reports/coverage.xml)

Lần chạy này không viết thêm test case và không kiểm thử lại trên hạ tầng. Kết quả Application được rà trong [test-cases.md](test-cases.md), [test-results.md](test-results.md) và [defect-register.md](defect-register.md).
