#
import datetime
from shlex import split
#
from pkg.ect.globals import config, opened_icon, closed_icon, aborted_icon


def get_mentions_channel(channel):
    mentions_channel = []

    for member in channel.members:
        if not member.bot:
            if member.mention[2] != '!':
                mentions_channel.append(member.mention)
            if member.mention[2] == '!':
                mention_clean = member.mention[:2] + member.mention[3:]
                mentions_channel.append(mention_clean)

    return mentions_channel


def has_admin_role(member):
    config.read_file(open('config.ini'))
    admin_list = config.get('admin', 'admin_roles').split(',')

    user_role_ids = [str(role.id) for role in member.roles]

    admin_list_set = set(admin_list)
    user_role_ids_set = set(user_role_ids)

    if admin_list_set & user_role_ids_set:
        return True
    else:
        return False


def get_weekday_ger(date):
    weekdays = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")

    time_split = date.split('.')

    dayobj = datetime.date(int(time_split[2]), int(time_split[1]), int(time_split[0]))
    dayint = dayobj.weekday()
    day = weekdays[dayint]

    return day


def get_cal_list(message, answer, r_type):
    answer_dic = {
        'accept': 3,
        'decline': 4,
        'pending': 5
    }

    # PULL LIST
    list_mentions_unc = split(message.embeds[0].fields[answer_dic.get(answer)].value)
    list_mentions_x = []

    # CLEAN UP "!" FROM MENTION
    for mention in list_mentions_unc:
        if mention[2] != '!':
            list_mentions_x.append(mention)
        if mention[2] == '!':
            mention_clean = mention[:2] + mention[3:]
            list_mentions_x.append(mention_clean)

    # UNIQUIFY
    list_mentions = list(dict.fromkeys(list_mentions_x))

    # REMOVE PLACEHOLDER ENTRY
    if list_mentions:
        if list_mentions[0] == ('*Placeholder User*' or ''):
            list_mentions.clear()
            return list_mentions

    # MENTION TO ID -> MEMBER LIST
    list_ids = [(int(user_mention[2:-1])) for user_mention in list_mentions]
    list_members = [message.guild.get_member(id_user) for id_user in list_ids]

    # RETURN TYPE
    if r_type == 'member':
        return list_members

    if r_type == 'mention':
        return list_mentions

    if r_type == 'id':
        return list_ids

    else:
        return None


def get_cal_info(msg, info):
    if info == 'title':
        return msg.embeds[0].title

    elif info == 'day':
        day = msg.embeds[0].fields[0].name
        info_split = split(day)
        return info_split[1]

    elif info == 'date':
        date = msg.embeds[0].fields[0].value
        info_split = split(date)
        return info_split[1]

    elif info == 'time':
        time = msg.embeds[0].fields[2].name
        info_split = split(time)
        return info_split[1]

    elif info == 'footer_icon_url':
        icon_url = msg.embeds[0].footer.icon_url
        return icon_url

    else:
        return None


def format_time(time):
    # REMOVE . AND : & APPEND MINUTE
    hour = None
    minute = 0

    time = time.replace(':', '')
    time = time.replace('.', '')

    if len(time) == 1:
        hour = int(time)
    if len(time) >= 2:
        hour = int(time[:2])

    if len(time) == 3:
        minute = int(time[2])
    if len(time) >= 4:
        minute = int(time[2:])

    # CHECK TIME
    try:
        check_time = datetime.time(int(hour), int(minute))
    except:
        return None

    # TIME TO STRING
    ok_date = datetime.time.strftime(check_time, '%H:%M')

    return ok_date


def format_date(date):
    try:
        # SPLIT & APPEND 20/2020
        date = date.split('.')

        if len(date) <= 2:
            date.append(datetime.date.today().strftime('%Y'))
        else:
            if len(date[2]) == 2:
                date[2] = '20' + date[2]
            if date[2] in {'', ' '}:
                date[2] = datetime.date.today().strftime('%Y')

        # CHECK DATE
        try:
            check_date = datetime.date(int(date[2]), int(date[1]), int(date[0]))
        except:
            return None

        # DATE TO STRING
        ok_time = datetime.date.strftime(check_date, '%d.%m.%y')

        return ok_time
    except:
        return None


def is_bb(user):
    if user.id == 0:
        return True
    else:
        return False


def gspread_bool(upper_bool):
    if upper_bool == 'TRUE':
        return True
    if upper_bool == 'FALSE':
        return False


def cal_is_openend(msg):
    if msg.embeds[0].footer.icon_url == opened_icon:
        return True
    else:
        return False


def cal_is_closed(msg):
    if msg.embeds[0].footer.icon_url == closed_icon:
        return True
    else:
        return False


def cal_is_aborted(msg):
    if msg.embeds[0].footer.icon_url == aborted_icon:
        return True
    else:
        return False
