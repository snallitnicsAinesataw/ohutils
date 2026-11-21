from .util import startEnd, _request
from .config import Config, getGlobalConfig
from urllib.parse import quote


@startEnd
def getUnreadMsgNum(config: Config = None) -> int:
    """获取未读消息数。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.APIBase}api/im/unread-count?token={quote(config.token, safe='')}"
    return int(_request('get', 'json', 'getUnreadMsgNum', url, config=config)['data']['new_message_num'])


@startEnd
def getUnreadModerationNum(config: Config = None) -> dict:
    """获取未读审核日志数。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.APIBase}api/moderation/logs/unread-count?token={quote(config.token, safe='')}"
    return _request('get', 'json', 'getUnreadModerationNum', url, config=config)['data']


@startEnd
def getCommentRepliesNum(config: Config = None) -> int:
    """获取｢评论我的｣消息数。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.APIBase}api/im/comment-replies/unread-count?token={quote(config.token, safe='')}"
    return int(_request('get', 'json', 'getCommentRepliesNum', url, config=config)['data']['unread_count'])


@startEnd
def getMentionsNum(config: Config = None) -> int:
    """获取｢@我的｣消息数。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.APIBase}api/im/mentions/unread-count?token={quote(config.token, safe='')}"
    return int(_request('get', 'json', 'getMentionsNum', url, config=config)['data']['unread_count'])


@startEnd
def getUnreadCounts(config: Config = None) -> dict:
    """获取未读消息数。需要token。"""
    if config is None:
        config = getGlobalConfig()
    im = getUnreadMsgNum(config)
    mod = getUnreadModerationNum(config)
    mod['unread_moderation'] = mod['unread_count']
    del mod['unread_count']
    mod['unread_im'] = im
    mention = getMentionsNum(config)
    mod['unread_mentions'] = mention
    repl = getCommentRepliesNum(config)
    mod['unread_replies'] = repl
    return mod


@startEnd
def getIM(sender: int, offset: int = 0, config: Config = None) -> list:
    """获取与指定uid的私信记录。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.APIBase}api/im/conversations/{sender}/messages?offset={offset}"\
          f"&num={config.msgPerReq}&if_time_desc={int(not config.ascending)}&token={quote(config.token, safe='')}"
    return _request('get', 'json', 'getIM', url, config=config)['data']['message_list']


@startEnd
def getModeration(offset: int = 0, config: Config = None) -> list[dict]:
    """获取审核日志。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.APIBase}api/moderation/logs?offset={offset}&num={config.msgPerReq}&token={quote(config.token, safe='')}"
    return _request('get', 'json', 'getModeration', url, config=config)['data']['logs']


@startEnd
def sendIM(receiver: int, msg: str, config: Config = None):
    """发送私信至指定uid。需要token。"""
    if config is None:
        config = getGlobalConfig()
    data = {'token': quote(config.token, safe=''), 'receiver': receiver, 'message': msg}
    return _request('post', 'json', "sendIM", f"https://{config.APIBase}api/im/messages", config=config, data=data)


@startEnd
def getCommentReplies(offset: int = 0, config: Config = None) -> list[dict]:
    """获取｢评论我的｣消息。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f'https://{config.APIBase}api/im/comment-replies?offset={offset}&num={config.msgPerReq}&token={quote(config.token, safe="")}'
    return _request('get', 'json', 'getCommentReplies', url, config=config)['data']['list']


@startEnd
def getMentions(offset: int = 0, config: Config = None) -> list[dict]:
    """获取｢@我的｣消息。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f'https://{config.APIBase}api/im/mentions?offset={offset}&num={config.msgPerReq}&token={quote(config.token, safe="")}'
    return _request('get', 'json', 'getMentions', url, config=config)['data']['list']


@startEnd
def readAllReplies(config: Config = None) -> dict:
    """全部已读｢评论我的｣。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"{config.APIBase}/api/im/comment-replies/read-all/"
    return _request('patch', 'json', 'readAllReplies', url, config=config, data={'token': quote(config.token, safe="")})


@startEnd
def getConversations(offset: int = 0, num: int = 12, config: Config = None) -> list[dict]:
    """获取消息列表。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f'https://{config.APIBase}api/im/conversations?offset={offset}&num={num}' \
          f'&if_time_desc={int(not config.ascending)}&token={quote(config.token, safe="")}'
    return _request('get', 'json', 'getConversations', url, config=config)['data']['user_list']


@startEnd
def withdrawMsg(msg_id: int, config: Config = None):
    """撤回消息。需要token。"""
    if config is None:
        config = getGlobalConfig()
    url = f"https://{config.APIBase}api/im/messages/{msg_id}"
    _request('delete', 'json', 'deleteMsg', url, config=config, data={'token': quote(config.token, safe="")})
