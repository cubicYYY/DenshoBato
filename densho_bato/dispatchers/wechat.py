from wechatpy import WeChatClient

from densho_bato.dispatchers.base import Dispatcher


class WeChatDispatcher(Dispatcher):
    """Sends formatted template messages to WeChat users."""

    def __init__(self, appid: str, secret: str) -> None:
        self._client = WeChatClient(appid, secret)

    def send(self, payload: dict) -> None:
        """Send a WeChat template message.

        Expected payload keys:
            user_id:     Target WeChat user OpenID.
            template_id: WeChat template message ID.
            data:        Template data dict.
            url:         (optional) Click-through URL.
        """
        self._client.message.send_template(
            user_id=payload["user_id"],
            template_id=payload["template_id"],
            data=payload["data"],
            url=payload.get("url"),
        )
