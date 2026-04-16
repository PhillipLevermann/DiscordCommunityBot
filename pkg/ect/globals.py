import asyncio
from configparser import ConfigParser

lock_calendar = asyncio.Lock()

config = ConfigParser()
config.read_file(open('config.ini'))

pleb_server = config.getint('id', 'pleb_server')
pleb_bot = config.getint('id', 'pleb_bot')

opened_icon = 'https://example.com/redacted-open.png'
closed_icon = 'https://example.com/redacted-closed.png'
aborted_icon = 'https://example.com/redacted-abort.png'
logo_cp = 'https://example.com/redacted-logo.png'

emoji_accept = "<:accept:740477949102260335>"
emoji_decline = "<:decline:740477949358243840>"
emoji_pending = '<:pending:740477949249191957>'
emoji_ping = "📣"
emoji_edit = "📝"
emoji_abort = "<:abort:742675842303393843>"
emoji_blank = '<:blank:740481790011113522>'

emoji_r_tank = '<:tank:740421132640976927>'
emoji_r_heal = '<:heal:740421132334792735>'
emoji_r_dd = '<:dd:740421132284592210>'
emoji_r_trial = '<:trial:751571404302057612>'

emoji_r_o_tank = '<:offtank:749888563788775444>'
emoji_r_o_heal = '<:offheal:749888563495305248>'
emoji_r_o_dd = '<:offdd:749888563679723520>'
emoji_r_o_tankheal = '<:offtankheal:749888563834781786>'
emoji_r_o_tankdd = '<:offtankdd:749888563788644473>'
emoji_r_o_healdd = '<:offhealdd:749888563520471113>'

emoji_tank = '🛡️'
emoji_heal = '➕'
emoji_dd = '⚔️'
emoji_trial = 'T'

emoji_date = '<:date:740477949169369088>'
emoji_time = '<:time:740477949551050762>'
emoji_grp = '<:group:740463708190408704>'

propag = (
    'https://example.com/redacted-13-1.png',
    'https://example.com/redacted-6-1.png',
    'https://example.com/redacted-5-1.png',
    'https://example.com/redacted-3-1.png',
    'https://example.com/redacted-2-1.png',
    'https://example.com/redacted-1-1.png'
)
