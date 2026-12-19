from app.services.inventory import canonical_server_name, match_server


def test_instance_maps_to_web01(seeded):
    with seeded.app_context():
        server = match_server("192.168.10.11:9100")
        assert server is not None
        assert server.name == "WEB01"
        assert canonical_server_name("192.168.10.13:9182") == "WIN01"
        assert canonical_server_name("localhost:9090") == "MON01"
        assert canonical_server_name("192.168.10.10:9100") == "MON01"


def test_unspecified_azure_address_is_not_configured(seeded):
    from app.services.inventory import azure_settings
    from app.validation import is_unspecified_address

    assert is_unspecified_address("") is True
    assert is_unspecified_address("203.0.113.10") is False
    seeded.config["AZURE01_IP"] = ".".join(["0", "0", "0", "0"])
    with seeded.app_context():
        settings = azure_settings()
    assert settings["configured"] is False
    assert settings["ip"] == ""
