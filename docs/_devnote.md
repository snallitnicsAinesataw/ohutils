 - seiga -> 静画
 - collection -> 合集
 - blog -> 动态 (n.)
 - request.is_chat=True <=> 禁forceToken 
 - window.fetch = function(...args) {console.log('fetch request:', args)}; 
 - 使用channel_only时，即使动态存在，未登录/不在频道内 会返回BIDError。
 - 强行指定 未加入的频道id 发布 会自动 加入 并 订阅: 
   - `ot.blog_api.postBlog('可见性?', '_', channel_id=507, channel_only=True)`会自动加入cid=507。
 - 我怎么搞不明白这个可见性了。
 - 服了每次怎么都是在实际写代码的时候才发现有要加的字段。
 - `ot.user_api.getBlogCollItems(944, 'notexist')`抛ServerError
 - PERM_NOBODY属性频道不允许channel_only，但只在前端限制。
 - 弹幕的render是干什么用的？遗留？
 - `ot.vid_api.sendDanmaku(33171, 'render_ptcss', 0.5, render='transform:rotate(180deg);')`抛ServerError
 - 似乎是只要render非空就抛ServerError。
 - 在访问`/api/media/search?offset=0&num=20&media_id_desc=1&token=...`时返回`{"status": "error","message": "system_error","error_details":"Table 'ottosql.favorite' doesn't exist"}`
 - 在_request里加上了对error_details的处理。
 - connectChat()输入除main以外的房间名会在连上之后扔一个0x08(goodbye)帧把你踢了。
 - sendDanmaku()允许未审核的vid，sendVideoComment()不可。
 - 使用未在频道里的token发布指定channel动态抛NotChannelMemberError。这正常，但是记一下。
 - "channel_id":507,"channel_only_visible":1
 - missing_argument: `缺少必要参数`,
    error_token: `无效的登录凭证`,
    content_too_long: `评论内容过长`,
    content_too_short: `评论内容过短`,
    error_type: `参数类型错误`,
    error_vid: `无效的视频ID`,
    error_bid: `无效的动态ID`,
    error_vcid: `无效的视频评论ID`,
    error_bcid: `无效的动态评论ID`,
    error_parent_vcid: `无效的评论ID`,
    error_parent_bcid: `无效的评论ID`,
    error_parent: `不支持多层回复`,
    warn: `评论包含敏感内容，已送审`,
    blocked: `已被相关用户拉黑`,
    no_permission: `无权删除该评论`,
    too_many_requests: `评论过于频繁，请稍后再试`,
    already_pinned: `该评论已置顶`,
    pin_not_found: `该评论未置顶`,
    pin_limit_reached: `置顶数量已达上限`,
    not_root_comment: `仅允许置顶根评论`,
    system_error: `系统错误，请稍后重试`
 - search.sensitive_warning.message
 - 
 - `salt=0x73616c74`
 - 
