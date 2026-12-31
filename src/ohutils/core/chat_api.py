import json
import threading
import time
from threading import Thread
from .util import startEnd, _request, logger, _c
from .config import Config, getGlobalConfig
import websocket
from ._const import _YELLOW, _GRAY, _RED
from typing import Optional, Callable, Any, Union, Tuple
from urllib.parse import quote


class ChatClient(websocket.WebSocketApp):
    def __init__(self,
                 token: str = None,
                 room: str = 'main',
                 guest: bool = False,
                 config: Config = None,
                 on_open: Callable[[websocket.WebSocketApp], None] = None,
                 on_message: Callable[[websocket.WebSocketApp, dict], None] = None,
                 on_error: Callable[[websocket.WebSocketApp, Any], None] = None,
                 on_close: Callable[[websocket.WebSocketApp, Any, Any], None] = None,
                 on_ping: Callable = None,
                 on_pong: Callable = None,
                 on_reconnect: Callable[[websocket.WebSocketApp], None] = None,
                 on_chat: Callable[[websocket.WebSocketApp, dict], None] = None,
                 on_online_change: Callable[[websocket.WebSocketApp, dict], None] = None,
                 on_welcome: Callable[[websocket.WebSocketApp, dict], None] = None,
                 heartbeat_interval: int = 30
                 ):
        """聊天室客户端。websocket.WebSocketApp的包装。
        通常不需直接实例化，而是使用connectChat()创建。如需直接使用，参数含义与connectChat()一致。"""
        self._url = f'wss://{config.chatAPIBase}ws?room={room}' + ('' if guest else f'&token={quote(token, safe="")}')
        self.ws = None
        self._token = token
        self.room = room
        self._guest = guest
        self._config = config
        self._user_on_open = on_open
        self._user_on_message = on_message
        self._user_on_error = on_error
        self._user_on_close = on_close
        self._user_on_ping = on_ping
        self._user_on_pong = on_pong
        self._user_on_reconnect = on_reconnect
        self._user_on_chat = on_chat
        self._user_on_online_change = on_online_change
        self._user_on_welcome = on_welcome
        self._pinged = False
        self._running = False
        self._beat_interval = heartbeat_interval
        super().__init__(self._url,
                         header=self._config.headers,
                         on_open=self._on_open,
                         on_reconnect=self._on_reconnect,
                         on_message=self._on_message,
                         on_error=self._on_error,
                         on_close=self._on_close,
                         on_ping=self._on_ping,
                         on_pong=self._on_pong)

    def _on_open(self, ws):
        # 默认函数。
        if self._user_on_open:
            self._user_on_open(ws)
        self._running = True

        def heartbeat():
            while self._running:
                time.sleep(self._beat_interval)
                if self._pinged:
                    logger.error(
                        f'[ChatClient/heartbeat]{_c(_YELLOW,"did not receive pong after ping",self._config)}')
                if self.sock and self.sock.connected:
                    self._pinged = True
                    self.send(json.dumps({'type': 'ping'}))  # 发送心跳包

        thread = threading.Thread(target=heartbeat, daemon=True)
        thread.start()  # 启动新线程
        if self._config.verbose:
            logger.info(f"[ChatClient]connected to room '{self.room}', heartbeat thread {thread.name} started")

    def _on_message(self, ws, msg: str):
        # 默认函数。
        data: dict = json.loads(msg)
        type_ = data.get('type')
        if type_ == 'pong':
            if not self._pinged:
                logger.warning('[ChatClient/heartbeat]' +
                               _c(_YELLOW, "receive pong without ping. This shouldn't happen.", self._config))
            self._pinged = False
        elif type_ == 'welcome':
            if self._user_on_welcome:
                self._user_on_welcome(ws, data)
            else:
                self.uid = data.get('uid')
                self.name = data.get('username')
                self.mute = data.get('mute')
                self.is_admin = bool(data.get('is_admin'))
                self.announcement: Optional[dict] = data.get('pinned_announcement')
                self.role = data.get('role')
                if self._config.verbose:
                    if self._guest:
                        logger.info(f'[ChatClient/msg:welcome]Welcome! (guest)')
                    else:
                        logger.info(f'[ChatClient/msg:welcome]Welcome {self.name}(ou{self.uid})! ({self.role})')
        elif type_ == 'online_count':
            if self._user_on_online_change:
                self._user_on_online_change(ws, data)
            elif self._config.verbose:
                t_ = f'Online count:{data["count"]} @{round(time.time(), 3)}'
                logger.info('[ChatClient/msg:online]'+_c(_GRAY, t_, self._config))
        elif type_ == 'message':
            if self._user_on_chat:
                self._user_on_chat(ws, data)
            elif self._config.verbose:
                logger.info('[ChatClient/msg:chat]'
                            f'id={data["id"]} @ {data["created_at"]}: <ou{data["uid"]}> {data["content"]}' +
                            (f'  (reply id={data["reply"]["id"]})' if data["reply"] is not None else ''))
        elif type_ == 'message_deleted' and self._config.verbose:
            logger.info(f'[ChatClient/msg:delMsg]id={data["id"]} deleted in room \'{self.room}\'')
        if self._user_on_message:
            self._user_on_message(ws, data)

    def _on_error(self, ws, e):
        if self._user_on_error:
            self._user_on_error(ws, e)
        else:
            logger.error(f'[ChatClient/error]{_c(_RED, e, self._config)}')

    def _on_close(self, ws, code, msg):
        if self._user_on_close:
            self._user_on_close(ws, code, msg)
        elif self._config.verbose:
            logger.info('[ChatClient]connection closed' + (f' with code {code}' if code is not None else ''))

    def _on_ping(self, *args, **kwargs):
        if self._user_on_ping:
            self._user_on_ping(*args, **kwargs)

    def _on_pong(self, *args, **kwargs):
        if self._user_on_pong:
            self._user_on_pong(*args, **kwargs)

    def _on_reconnect(self, ws):
        if self._user_on_reconnect:
            self._user_on_reconnect(ws)
        elif self._config.verbose:
            logger.info(f'[ChatClient/reconnect]{_c(_YELLOW, "reconnect triggered", self._config)}')

    def stop(self):
        """停止心跳并关闭连接。"""
        self._running = False
        self._pinged = False
        if self.sock and self.sock.connected:
            self.close()

    def sendMsg(self, content: str, reply_id: int = None):
        """发送聊天消息。"""
        if self._guest:
            return
        load = {'type': 'message', 'content': content}
        if reply_id is not None:
            load['reply'] = reply_id
        self.send(json.dumps(load))

    def deleteMsg(self, msg_id: int):
        """删除聊天消息。"""
        if self._guest:
            return
        return deleteMessage(msg_id, self._token, self._config)

    def block(self, uid: int):
        """拉黑指定uid。"""
        if self._guest:
            return
        return blockUser(uid, self._token, self._config)

    def unblock(self, uid: int):
        """取消拉黑指定uid。"""
        if self._guest:
            return
        return unblockUser(uid, self._token, self._config)

    def getBlockUsers(self) -> list:
        """获取已拉黑的用户。"""
        if self._guest:
            return []
        return getBlockUsers(self._token, self._config)

    def __repr__(self):
        if self.uid:
            return f"<ChatClient(uid{self.uid} in room '{self.room}')>"
        else:
            return f"<ChatClient(room '{self.room}')>"

    def __str__(self):
        return self.__repr__()


@startEnd
def getChatToken(config: Config = None) -> str:
    """获取聊天室chat_token。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.chatAPIBase}api/auth/exchange/"
    d = _request('post', 'json', 'getChatToken', url, config=config, data={'main_token': quote(config.token, safe='')}, is_chat=True)
    return d['data']['chat_token']


@startEnd
def me(chat_token: str, config: Config = None) -> dict:
    """获取chat_token对应用户的信息。需要chat_token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.chatAPIBase}api/auth/me/"
    return _request('get', 'json', 'me', url, config=config, is_chat=True, chat_token=chat_token)['data']


@startEnd
def getChats(config: Config = None) -> dict:
    """获取聊天室消息和公告。
    在config.forceToken=True时，会发送请求以获得chat_token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.chatAPIBase}api/rooms/main/messages?limit={config.msgPerReq}"
    chat_token = None
    if config.forceToken:
        chat_token = getChatToken(config)
    return _request('get', 'json', 'getChats', url, config=config, is_chat=True,
                    chat_token=chat_token if config.forceToken else None)['data']


def connectChat(room: str = 'main', config: Config = None, *, threaded: bool = True, beat_interval: int = 30,
                guest: bool = False,
                on_open: Callable[[websocket.WebSocketApp], None] = None,
                on_message: Callable[[websocket.WebSocketApp, dict], None] = None,
                on_error: Callable[[websocket.WebSocketApp, Any], None] = None,
                on_close: Callable[[websocket.WebSocketApp, Any, Any], None] = None,
                on_ping: Callable = None,
                on_pong: Callable = None,
                on_reconnect: Callable[[websocket.WebSocketApp], None] = None,
                on_chat: Callable[[websocket.WebSocketApp, dict], None] = None,
                on_online_change: Callable[[websocket.WebSocketApp, dict], None] = None,
                on_welcome: Callable[[websocket.WebSocketApp, dict], None] = None
                ) -> Union[tuple[ChatClient, Thread], ChatClient]:
    """自动获取chat_token并连接聊天室。在guest=False时需要token。
    threaded: 是否开启新线程运行客户端。若为True，则返回(ChatClient, Thread);
    否则返回ChatClient，此时需要手动调用client.run_forever()。
    """
    if config is None:
        config = getGlobalConfig()
    if not config.token and not guest:
        raise ValueError("非guest模式需要token")
    if guest:
        token = None
    else:
        token = getChatToken(config)
    client = ChatClient(token, room, guest, config, on_open=on_open, on_reconnect=on_reconnect, on_message=on_message,
                        on_error=on_error, on_ping=on_ping, on_chat=on_chat, on_close=on_close, on_pong=on_pong,
                        on_online_change=on_online_change, heartbeat_interval=beat_interval, on_welcome=on_welcome)
    if threaded:
        thread = threading.Thread(target=client.run_forever, daemon=True)
        thread.start()
        return client, thread
    else:
        return client


@startEnd
def deleteMessage(msg_id: int, chat_token: str, config: Config = None):
    """删除消息。需要chat_token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.chatAPIBase}/api/messages/{msg_id}"
    return _request('delete', 'json', 'deleteMsg', url, config=config, is_chat=True, chat_token=chat_token)


@startEnd
def blockUser(uid: int, chat_token: str, config: Config = None):
    """拉黑指定uid。需要chat_token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.chatAPIBase}api/blocks/"
    return _request('post', 'json', 'blockUser', url, config=config, is_chat=True, chat_token=chat_token,
                    data={'uid': uid})


@startEnd
def unblockUser(uid: int, chat_token: str, config: Config = None):
    """取消拉黑指定uid。需要chat_token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.chatAPIBase}api/blocks/{uid}"
    return _request('delete', 'json', 'unblockUser', url, config=config, is_chat=True, chat_token=chat_token)


@startEnd
def getBlockUsers(chat_token: str, config: Config = None) -> list:
    """获取已被拉黑的用户。需要chat_token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.chatAPIBase}api/blocks/"
    data = _request('get', 'json', 'getBlockUsers', url, config=config, is_chat=True, chat_token=chat_token)
    return data['data']['block_list']
