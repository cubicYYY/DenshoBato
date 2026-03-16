import logging

from densho_bato.dispatchers import PseudoDispatcher


class TestPseudoDispatcher:
    def test_logs_payload(self, caplog):
        d = PseudoDispatcher()
        payload = {"msg": "hello", "key": 42}
        with caplog.at_level(logging.INFO, logger="densho_bato.pseudo"):
            d.send(payload)
        assert str(payload) in caplog.text

    def test_custom_log_level(self, caplog):
        d = PseudoDispatcher(level=logging.WARNING)
        with caplog.at_level(logging.WARNING, logger="densho_bato.pseudo"):
            d.send({"test": True})
        assert "True" in caplog.text
