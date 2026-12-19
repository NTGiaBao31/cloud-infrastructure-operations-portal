# Test tuần 13

Plan: [test-plan.md](test-plan.md). Kết quả: [test-results.md](test-results.md).

Ba test mới:

- `tests/test_prometheus.py::test_monitoring_backend_down_leaves_an_answering_host_healthy`
- `tests/test_prometheus.py::test_monitoring_backend_down_still_marks_a_silent_host_unreachable`
- `tests/test_inventory.py::test_unspecified_azure_address_is_not_configured`

142 test có trước các case này giữ nguyên assertion.
