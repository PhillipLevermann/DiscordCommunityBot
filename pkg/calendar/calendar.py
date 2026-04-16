#
import discord
#
from pkg.calendar.roster import get_roster_id, get_roster_name, cal_log_insert_row, cal_archive_insert
from pkg.ect.get_stuff import *
from pkg.ect.globals import *

calendar_keyring_lock = asyncio.Lock()
calendar_keyring = {}


async def cal_get_lock(msg_id):
    with await calendar_keyring_lock:
        global calendar_keyring
        int_msg_id = int(msg_id)

        if int_msg_id in calendar_keyring:
            lock = calendar_keyring.get(int_msg_id)
            print(f'getting lock...')
            return lock
        else:
            calendar_keyring[msg_id] = asyncio.Lock()
            lock = calendar_keyring.get(int_msg_id)
            print(f'creating lock...')
            return lock


async def cal_del_lock(msg_id):
    with await calendar_keyring_lock:
        int_msg_id = int(msg_id)
        if int_msg_id in calendar_keyring:
            print(f'deleting lock...')
            calendar_keyring.pop(int_msg_id)


async def cal_archive(message):
    # GET EMBED
    msg_embed = message.embeds[0]

    # GET RAW LISTS
    l_acc_tanks = split(msg_embed.fields[7].value)
    l_pen_tanks = split(msg_embed.fields[9].value)

    l_acc_heals = split(msg_embed.fields[10].value)
    l_pen_heals = split(msg_embed.fields[12].value)

    l_acc_dds = split(msg_embed.fields[13].value)
    l_pen_dds = split(msg_embed.fields[15].value)

    l_declined = split(msg_embed.fields[16].value)

    lists = [l_acc_tanks, l_pen_tanks, l_acc_heals, l_pen_heals, l_acc_dds, l_pen_dds]

    # CLEAR EMPTY / REMOVE USER & EMOTES
    for alist in lists:
        if alist[0] == '\u200b':
            alist.clear()
        else:
            del alist[::2]

    # GET DAY/TIME
    tag = get_cal_info(message, 'day')
    datum = get_cal_info(message, 'date')
    zeit = get_cal_info(message, 'time')

    raidtag = f'{tag}, {datum}'

    # CHECK IF ABORTED
    titel = get_cal_info(message, 'title')
    icon_url = get_cal_info(message, 'footer_icon_url')

    raid_status = ''
    if titel == 'EVENT CANCELED' or icon_url == aborted_icon:
        raid_status = 'CANCELED'

    await cal_archive_insert([raid_status, raidtag, zeit,
                              '\n'.join(l_acc_tanks), '\n'.join(l_acc_heals), '\n'.join(l_acc_dds),
                              '\n'.join(l_pen_tanks), '\n'.join(l_pen_heals), '\n'.join(l_pen_dds),
                              '\n'.join(l_declined)])


async def calendar_embed_create(self, date_i, time_i, title, description):
    config.read_file(open('config.ini'))

    channel = self.client.get_channel(config.getint('calendar', 'cal_channel'))

    # CHECK & FORMAT DATE
    date = format_date(date_i)
    time = format_time(time_i)

    roster = await get_roster_id()

    inv_tanks = []
    inv_heals = []
    inv_dds = []

    l_inv_all = [inv_tanks, inv_heals, inv_dds]

    for raider in roster.values():
        off_role = {
            'Tank': emoji_r_o_tank,
            'Heal': emoji_r_o_heal,
            'DD': emoji_r_o_dd,
            'Tank/Heal': emoji_r_o_tankheal,
            'Tank/DD': emoji_r_o_tankdd,
            'Heal/DD': emoji_r_o_healdd
        }

        if raider.r_main == 'Tank':
            if raider.trial == 'TRUE':
                inv_tanks.append(f'{emoji_r_trial} {raider.name}')
            else:
                inv_tanks.append(f'{off_role.get(raider.r_off, emoji_blank)} {raider.name}')

        elif raider.r_main == 'Heal':
            if raider.trial == 'TRUE':
                inv_heals.append(f'{emoji_r_trial} {raider.name}')
            else:
                inv_heals.append(f'{off_role.get(raider.r_off, emoji_blank)} {raider.name}')

        else:
            if raider.trial == 'TRUE':
                inv_dds.append(f'{emoji_r_trial} {raider.name}')
            else:
                inv_dds.append(f'{off_role.get(raider.r_off, emoji_blank)} {raider.name}')

    inv_all = inv_tanks + inv_heals + inv_dds

    # ADD '\u200b' IF EMPTY
    for alist in l_inv_all:
        if not alist:
            alist.append('\u200b')

    # print(sum(len(i) for i in inv_tanks))
    # print(sum(len(i) for i in inv_heals))
    # print(sum(len(i) for i in inv_dds))

    # EMBED
    cal_embed = discord.Embed(title=title, description=description, color=discord.Colour.purple())
    # AUTHOR
    cal_embed.set_author(name='Community Bot', url=config.get('links', 'website'),
                         icon_url=logo_cp)
    # FOOTER
    cal_embed.set_footer(text=f'Invites open', icon_url=opened_icon)

    fields = [
        # DAY & DATE
        (f'{emoji_date} {get_weekday_ger(date)}',
         f'{emoji_blank} {date}', True),
        # BLANK
        ('\u200b',
         '\u200b', True),
        # GRP SIZE & TIME
        (f'{emoji_time} {time}',
         '\u200b', True),

        # BLANK
        ('\u200b',
         '\u200b', False),

        # ACCEPTED
        (f'{emoji_accept} Accepted (0)',
         '\u200b', True),
        # BLANK
        ('\u200b',
         '\u200b', True),
        # PENDING
        (f'{emoji_pending} Pending ({str(len(inv_all))})',
         '\u200b', True),

        # TANKS ACCEPTED
        (f'{emoji_r_tank} Tanks (0)',
         '\u200b', True),
        # BLANK
        ('\u200b',
         '\u200b', True),
        # TANKS PENDING
        (f'{emoji_r_tank} Tanks ({len(inv_tanks)})',
         '\n'.join(inv_tanks), True),

        # HEALS ACCEPTED
        (f'{emoji_r_heal} Heals (0)',
         '\u200b', True),
        # BLANK
        ('\u200b',
         '\u200b', True),
        # HEALS PENDING
        (f'{emoji_r_heal} Heals ({len(inv_heals)})',
         '\n'.join(inv_heals), True),

        # DDs ACCEPTED
        (f'{emoji_r_dd} DDs (0)',
         '\u200b', True),
        # BLANK
        ('\u200b',
         '\u200b', True),
        # DDs PENDING
        (f'{emoji_r_dd} DDs ({len(inv_dds)})',
         '\n'.join(inv_dds), True),

        # DECLINED
        (f'{emoji_decline} Declined (0)',
         '\u200b', False)
    ]

    # CREATE FIELDS
    for name, value, inline in fields:
        cal_embed.add_field(name=name, value=value, inline=inline)
    # SEND EMBED
    embed_sent = await channel.send('@everyone Neuer Kalendereintrag!', embed=cal_embed)
    await embed_sent.edit(content=None, embed=cal_embed)
    # ADD EMOJIS
    await add_emojis(embed_sent, emoji_accept, emoji_decline, )

    return embed_sent


async def calendar_embed_edit(message, date_n, time_n, name_n, descr_n):
    lock = await cal_get_lock(message.id)

    with await lock:
        date_f = format_date(date_n)
        time_f = format_time(time_n)

        embed_old = message.embeds[0]

        embed_edit = discord.Embed(title=name_n, description=descr_n, color=embed_old.colour)

        embed_edit.set_author(name=embed_old.author.name,
                              url=embed_old.author.url, icon_url=embed_old.author.icon_url)
        embed_edit.set_footer(text=embed_old.footer.text, icon_url=embed_old.footer.icon_url)

        for field in embed_old.fields:
            embed_edit.add_field(name=field.name, value=field.value, inline=field.inline)

        embed_edit.set_field_at(0,
                                name=f'{emoji_date} {get_weekday_ger(date_f)}',
                                value=f'{emoji_blank} {date_f}',
                                inline=embed_old.fields[0].inline)
        embed_edit.set_field_at(2,
                                name=f'{emoji_time} {time_f}',
                                value=embed_old.fields[2].value,
                                inline=embed_old.fields[2].inline)

        await message.edit(embed=embed_edit)
        return True


async def calendar_embed_answer(message, userid, answer, forced):
    lock = await cal_get_lock(message.id)
    with await lock:
        old_answer = 'pending'

        # GET ROSTER
        roster_id = await get_roster_id()
        roster_name = await get_roster_name()

        if roster_id.get(userid) is None:
            print(f'"{userid}" not in Roster')
            return

        # GET EMBED
        msg_embed = message.embeds[0]

        # GET RAW LISTS
        l_acc_tanks = split(msg_embed.fields[7].value)
        l_pen_tanks = split(msg_embed.fields[9].value)

        l_acc_heals = split(msg_embed.fields[10].value)
        l_pen_heals = split(msg_embed.fields[12].value)

        l_acc_dds = split(msg_embed.fields[13].value)
        l_pen_dds = split(msg_embed.fields[15].value)

        l_declined = split(msg_embed.fields[16].value)

        lists = [l_acc_tanks, l_pen_tanks, l_acc_heals, l_pen_heals, l_acc_dds, l_pen_dds]

        # CHECK OLD ANSWER
        if roster_id.get(userid).name in l_acc_tanks or \
                roster_id.get(userid).name in l_acc_heals or \
                roster_id.get(userid).name in l_acc_dds:
            old_answer = 'accept'
        elif roster_id.get(userid).name in l_declined:
            old_answer = 'decline'

        # CLEAR EMPTY / REMOVE USER & EMOTES
        for alist in lists:
            if alist[0] == '\u200b':
                alist.clear()
            else:
                del alist[::2]
                if roster_id.get(userid).name in alist:
                    alist.remove(roster_id.get(userid).name)

        if l_declined[0] == '\u200b':
            l_declined.clear()
        else:
            if roster_id.get(userid).name in l_declined:
                l_declined.remove(roster_id.get(userid).name)

        # APPEND USER & SORT
        if answer == 'accept':
            if roster_id.get(userid).r_main == 'Tank':
                l_acc_tanks.append(roster_id.get(userid).name)
                l_acc_tanks.sort()

            elif roster_id.get(userid).r_main == 'Heal':
                l_acc_heals.append(roster_id.get(userid).name)
                l_acc_heals.sort()

            elif roster_id.get(userid).r_main == 'DD':
                l_acc_dds.append(roster_id.get(userid).name)
                l_acc_dds.sort()

        if answer == 'pending':
            if roster_id.get(userid).r_main == 'Tank':
                l_pen_tanks.append(roster_id.get(userid).name)
                l_pen_tanks.sort()

            elif roster_id.get(userid).r_main == 'Heal':
                l_pen_heals.append(roster_id.get(userid).name)
                l_pen_heals.sort()

            elif roster_id.get(userid).r_main == 'DD':
                l_pen_dds.append(roster_id.get(userid).name)
                l_pen_dds.sort()

        if answer == 'decline':
            l_declined.append(roster_id.get(userid).name)
            l_declined.sort()

        if answer == 'delete':
            pass

        # BUILD NEW LISTS
        off_role = {
            'Tank': emoji_r_o_tank,
            'Heal': emoji_r_o_heal,
            'DD': emoji_r_o_dd,
            'Tank/Heal': emoji_r_o_tankheal,
            'Tank/DD': emoji_r_o_tankdd,
            'Heal/DD': emoji_r_o_healdd
        }

        for alist in lists:
            for i, element in enumerate(alist):
                if roster_name.get(element).trial == 'TRUE':
                    alist[i] = f'{emoji_r_trial} {roster_name.get(element).name}'
                else:
                    alist[i] = (f'{off_role.get(roster_name.get(element).r_off, emoji_blank)} '
                                f'{roster_name.get(element).name}')

        len_acc_tanks, len_pen_tanks, len_acc_heals, len_pen_heals, len_acc_dds, len_pen_dds, len_declined = \
            len(l_acc_tanks), len(l_pen_tanks), len(l_acc_heals), len(l_pen_heals), len(l_acc_dds), len(l_pen_dds), \
            len(l_declined)

        for alist in lists:
            if not alist:
                alist.append('\u200b')
        if not l_declined:
            l_declined.append('\u200b')

        cal_embed = message.embeds[0]

        cal_embed.set_field_at(4, name=f'{emoji_accept} Accepted ({str(len_acc_tanks + len_acc_heals + len_acc_dds)})',
                               value=cal_embed.fields[4].value,
                               inline=cal_embed.fields[4].inline)
        cal_embed.set_field_at(6, name=f'{emoji_pending} Pending ({str(len_pen_tanks + len_pen_heals + len_pen_dds)})',
                               value=cal_embed.fields[6].value,
                               inline=cal_embed.fields[6].inline)

        cal_embed.set_field_at(7, name=f'{emoji_r_tank} Tanks ({str(len_acc_tanks)})',
                               value='\n'.join(l_acc_tanks),
                               inline=cal_embed.fields[7].inline)
        cal_embed.set_field_at(9, name=f'{emoji_r_tank} Tanks ({str(len_pen_tanks)})',
                               value='\n'.join(l_pen_tanks),
                               inline=cal_embed.fields[9].inline)

        cal_embed.set_field_at(10, name=f'{emoji_r_heal} Heals ({str(len_acc_heals)})',
                               value='\n'.join(l_acc_heals),
                               inline=cal_embed.fields[10].inline)
        cal_embed.set_field_at(12, name=f'{emoji_r_heal} Heals ({str(len_pen_heals)})',
                               value='\n'.join(l_pen_heals),
                               inline=cal_embed.fields[12].inline)

        cal_embed.set_field_at(13, name=f'{emoji_r_dd} DDs ({str(len_acc_dds)})',
                               value='\n'.join(l_acc_dds),
                               inline=cal_embed.fields[13].inline)
        cal_embed.set_field_at(15, name=f'{emoji_r_dd} DDs ({str(len_pen_dds)})',
                               value='\n'.join(l_pen_dds),
                               inline=cal_embed.fields[15].inline)

        cal_embed.set_field_at(16, name=f'{emoji_decline} Declined ({str(len_declined)})',
                               value='\n'.join(l_declined),
                               inline=cal_embed.fields[16].inline)

        await message.edit(embed=cal_embed)

    # GET CHANNEL, DATE , DAY, TITEL
    datetime_now = datetime.datetime.utcnow() + datetime.timedelta(hours=2)
    datetime_now_str = datetime_now.strftime('%d.%m.%y %H:%M')

    tag = get_cal_info(message, 'day')
    datum = get_cal_info(message, 'date')

    if not forced:
        # SEND ANSWER TO LOG CHANNEL
        # ACCEPT
        if answer == 'accept' and old_answer != answer:
            await cal_log_insert_row([datetime_now_str, tag + ', ' + datum, roster_id.get(userid).name, '✔️'])
        # DECLINE
        elif answer == 'decline' and old_answer == 'pending':
            await cal_log_insert_row([datetime_now_str, tag + ', ' + datum, roster_id.get(userid).name, '❌'])
        # ACCEPT -> DECLINE
        elif answer == 'decline' and old_answer == 'accept':
            await cal_log_insert_row([datetime_now_str, tag + ', ' + datum, roster_id.get(userid).name, '✔️⮕❌'])
        # DECLINE -> ACCEPT
        # if answer == 'accept' and old_answer == 'decline':
        #     await channel_log.send(f'**{user}** answered **{tag}**, **{datum}**: {emoji_accept} -> {emoji_decline} '
        #                            f'@here')


async def calendar_embed_open(msg):
    embed_old = msg.embeds[0]

    embed_edit = discord.Embed(title=embed_old.title, description=embed_old.description, color=discord.Colour.purple())

    embed_edit.set_author(name=embed_old.author.name, url=embed_old.author.url, icon_url=embed_old.author.icon_url)

    embed_edit.set_footer(text=f'Invites open',
                          icon_url=opened_icon)

    for field in embed_old.fields:
        embed_edit.add_field(name=field.name,
                             value=field.value,
                             inline=field.inline)

    await msg.clear_reactions()
    await add_emojis(msg, emoji_accept, emoji_decline)

    await msg.edit(embed=embed_edit)


async def calendar_embed_close(msg):
    lock = await cal_get_lock(msg.id)
    with await lock:
        embed_old = msg.embeds[0]

        embed_edit = discord.Embed(title=embed_old.title, description=embed_old.description, color=embed_old.colour)

        embed_edit.set_author(name=embed_old.author.name, url=embed_old.author.url, icon_url=embed_old.author.icon_url)

        embed_edit.set_footer(text=f'Invites closed',
                              icon_url=closed_icon)

        for field in embed_old.fields:
            embed_edit.add_field(name=field.name,
                                 value=field.value,
                                 inline=field.inline)

        await remove_emojis(msg, msg.author, emoji_accept, emoji_decline)

        await msg.edit(embed=embed_edit)


async def calendar_embed_abort(msg):
    embed_old = msg.embeds[0]

    embed_edit = discord.Embed(title='EVENT CANCELED', description=embed_old.description, color=discord.Colour.red())

    embed_edit.set_author(name=embed_old.author.name, url=embed_old.author.url, icon_url=embed_old.author.icon_url)

    embed_edit.set_footer(text=f'Invites closed', icon_url=aborted_icon)

    for field in embed_old.fields:
        embed_edit.add_field(name=field.name, value=field.value, inline=field.inline)

    await msg.clear_reactions()

    await msg.edit(embed=embed_edit)


async def calendar_ping(message, reason):
    lock = await cal_get_lock(message.id)
    with await lock:

        # GET ROSTER
        roster_name = await get_roster_name()

        # GET EMBED
        msg_embed = message.embeds[0]

        # GET RAW LISTS
        l_acc_tanks = split(msg_embed.fields[7].value)
        l_pen_tanks = split(msg_embed.fields[9].value)

        l_acc_heals = split(msg_embed.fields[10].value)
        l_pen_heals = split(msg_embed.fields[12].value)

        l_acc_dds = split(msg_embed.fields[13].value)
        l_pen_dds = split(msg_embed.fields[15].value)

        l_declined = split(msg_embed.fields[16].value)

        lists = [l_acc_tanks, l_pen_tanks, l_acc_heals, l_pen_heals, l_acc_dds, l_pen_dds]

        # CLEAR EMPTY / REMOVE USER & EMOTES
        for alist in lists:
            if alist[0] == '\u200b':
                alist.clear()
            else:
                del alist[::2]

        if l_declined[0] == '\u200b':
            l_declined.clear()

        # NAME LIST TO MEMBER
        accepted_raider = l_acc_dds + l_acc_heals + l_acc_dds
        accepted_member = []

        for raider_name in accepted_raider:
            raider_id = int(roster_name.get(raider_name).d_id)
            member = message.guild.get_member(raider_id)
            accepted_member.append(member)

        pending_raider = l_pen_tanks + l_pen_heals + l_pen_dds
        pending_member = []

        for raider_name in pending_raider:
            raider_id = int(roster_name.get(raider_name).d_id)
            member = message.guild.get_member(raider_id)

            if member is None:
                print(f'"{raider_id}" not in roster. Skipping Ping!')

            if member is not None:
                pending_member.append(member)

        # GET MSG INFO
        day = get_cal_info(message, 'day')
        date = get_cal_info(message, 'date')
        title = get_cal_info(message, 'title')

        # PING IF OPEN
        if cal_is_openend(message):
            for raider in pending_member:
                print(raider)
                await raider.send(f'Du hast den Invite am **{day}**, **{date}** für **{title}** '
                                  f'noch immer nicht beantwortet.\n'
                                  f'Bitte im Channel **<#{message.channel.id}>** so schnell wie mögich nachholen. '
                                  f'Link zum Kalendereintrag: \n\n{message.jump_url}')

            return len(pending_raider)

        # PING IF ABORTED
        if cal_is_aborted(message):
            for raider in accepted_member:
                await raider.send(f'The event on **{day}**, **{date}** was **canceled**. Reason:\n\n'
                                  f'**{reason}**')

            return len(accepted_raider)


####
async def calendar_embed_remove(message, edit_member_msg):
    for user in edit_member_msg.mentions:

        lock = await cal_get_lock(message.id)
        with await lock:

            if user.mention[2] == '!':
                clean_user_mention = user.mention[:2] + user.mention[3:]
            else:
                clean_user_mention = user.mention

            # PULL LISTS
            accepted_list = get_cal_list(message, 'accept', 'mention')
            declined_list = get_cal_list(message, 'decline', 'mention')
            pending_list = get_cal_list(message, 'pending', 'mention')
            all_lists = [accepted_list, declined_list, pending_list]

            # REMOVE USER FROM ALL LISTS
            for each_list in all_lists:
                if clean_user_mention in each_list:
                    each_list.remove(clean_user_mention)

            # SAVE LIST LENGTH
            num_pending = len(pending_list)
            num_declined = len(declined_list)
            num_accepted = len(accepted_list)

            # GENERATE MEMBERT LIST FOR ROLE COUNT
            member_mention = []
            for mention in accepted_list:
                if mention[2] != '!':
                    member_mention.append(mention)
                if mention[2] == '!':
                    mention_clean = mention[:2] + mention[3:]
                    member_mention.append(mention_clean)
            acc_list_ids = [(int(user_mention[2:-1])) for user_mention in member_mention]
            acc_list_members = [message.guild.get_member(id_user) for id_user in acc_list_ids]
            # ROLE COUNT
            config.read_file(open('config.ini'))

            tank, off_tank, heal, off_heal, dd, off_dd, trial = 0, 0, 0, 0, 0, 0, 0

            for member in acc_list_members:
                for role in member.roles:
                    if role.id == int(config.get('calendar', 'role_id_tank')):
                        tank += 1
                    elif role.id == int(config.get('calendar', 'role_id_off_tank')):
                        off_tank += 1
                    elif role.id == int(config.get('calendar', 'role_id_heal')):
                        heal += 1
                    elif role.id == int(config.get('calendar', 'role_id_off_heal')):
                        off_heal += 1
                    elif role.id == int(config.get('calendar', 'role_id_dd')):
                        dd += 1
                    elif role.id == int(config.get('calendar', 'role_id_off_dd')):
                        off_dd += 1
                    elif role.id == int(config.get('calendar', 'role_id_trial')):
                        trial += 1

            # ADD PLACEHOLDER ENTRY TO EMPTY LISTS
            for each_list in all_lists:
                if not each_list:
                    each_list.append('*Placeholder User*')

            # CREATE EMBED
            embed_old = message.embeds[0]

            # OLD FOOTER
            old_txt = embed_old.footer.text
            splt_old_txt = old_txt.split('|')

            embed_old.set_author(name=embed_old.author.name, url=embed_old.author.url,
                                 icon_url=embed_old.author.icon_url)
            embed_old.set_footer(text=f'{splt_old_txt[0]}| {emoji_tank}: {tank} ({off_tank}) | {emoji_heal}: {heal} '
                                      f'({off_heal}) | {emoji_dd}️: {dd} ({off_dd}) | {emoji_trial}: {trial}',
                                 icon_url=embed_old.footer.icon_url)

            embed_old.set_field_at(2, name=f'{emoji_grp} '
                                           f'{str(num_accepted)}/{str(num_pending + num_declined + num_accepted)}',
                                   value='\u200b' + "\n\u200b", inline=embed_old.fields[2].inline)

            embed_old.set_field_at(3, name=f'{emoji_accept} Accepted ({str(num_accepted)})',
                                   value='\n'.join(accepted_list),
                                   inline=True)

            embed_old.set_field_at(4, name=f'{emoji_decline} Declined ({str(num_declined)})',
                                   value='\n'.join(declined_list),
                                   inline=True)

            embed_old.set_field_at(5, name=f'{emoji_pending} Pending ({str(num_pending)})',
                                   value='\n'.join(pending_list),
                                   inline=True)

            # SEND EMBED
            await message.edit(embed=embed_old)


async def calendar_embed_remove_leave(message, leave_mention):
    lock = await cal_get_lock(message.id)
    with await lock:

        if leave_mention[2] == '!':
            clean_user_mention = leave_mention[:2] + leave_mention[3:]
        else:
            clean_user_mention = leave_mention

        # PULL LISTS
        accepted_list = get_cal_list(message, 'accept', 'mention')
        declined_list = get_cal_list(message, 'decline', 'mention')
        pending_list = get_cal_list(message, 'pending', 'mention')
        all_lists = [accepted_list, declined_list, pending_list]

        # REMOVE USER FROM ALL LISTS
        for each_list in all_lists:
            if clean_user_mention in each_list:
                each_list.remove(clean_user_mention)

        # SAVE LIST LENGTH
        num_pending = len(pending_list)
        num_declined = len(declined_list)
        num_accepted = len(accepted_list)

        # GENERATE MEMBERT LIST FOR ROLE COUNT
        member_mention = []
        for mention in accepted_list:
            if mention[2] != '!':
                member_mention.append(mention)
            if mention[2] == '!':
                mention_clean = mention[:2] + mention[3:]
                member_mention.append(mention_clean)
        acc_list_ids = [(int(user_mention[2:-1])) for user_mention in member_mention]
        acc_list_members = [message.guild.get_member(id_user) for id_user in acc_list_ids]
        # ROLE COUNT
        config.read_file(open('config.ini'))

        tank, off_tank, heal, off_heal, dd, off_dd, trial = 0, 0, 0, 0, 0, 0, 0

        for member in acc_list_members:
            for role in member.roles:
                if role.id == int(config.get('calendar', 'role_id_tank')):
                    tank += 1
                elif role.id == int(config.get('calendar', 'role_id_off_tank')):
                    off_tank += 1
                elif role.id == int(config.get('calendar', 'role_id_heal')):
                    heal += 1
                elif role.id == int(config.get('calendar', 'role_id_off_heal')):
                    off_heal += 1
                elif role.id == int(config.get('calendar', 'role_id_dd')):
                    dd += 1
                elif role.id == int(config.get('calendar', 'role_id_off_dd')):
                    off_dd += 1
                elif role.id == int(config.get('calendar', 'role_id_trial')):
                    trial += 1

        # ADD PLACEHOLDER ENTRY TO EMPTY LISTS
        for each_list in all_lists:
            if not each_list:
                each_list.append('*Placeholder User*')

        # CREATE EMBED
        embed_old = message.embeds[0]

        # OLD FOOTER
        old_txt = embed_old.footer.text
        splt_old_txt = old_txt.split('|')

        embed_old.set_author(name=embed_old.author.name, url=embed_old.author.url,
                             icon_url=embed_old.author.icon_url)
        embed_old.set_footer(text=f'{splt_old_txt[0]}| {emoji_tank}: {tank} ({off_tank}) | {emoji_heal}: {heal} '
                                  f'({off_heal}) | {emoji_dd}️: {dd} ({off_dd}) | {emoji_trial}: {trial}',
                             icon_url=embed_old.footer.icon_url)

        embed_old.set_field_at(2, name=f'{emoji_grp} '
                                       f'{str(num_accepted)}/{str(num_pending + num_declined + num_accepted)}',
                               value='\u200b' + "\n\u200b", inline=embed_old.fields[2].inline)

        embed_old.set_field_at(3, name=f'{emoji_accept} Accepted ({str(num_accepted)})',
                               value='\n'.join(accepted_list),
                               inline=True)

        embed_old.set_field_at(4, name=f'{emoji_decline} Declined ({str(num_declined)})',
                               value='\n'.join(declined_list),
                               inline=True)

        embed_old.set_field_at(5, name=f'{emoji_pending} Pending ({str(num_pending)})',
                               value='\n'.join(pending_list),
                               inline=True)

        # SEND EMBED
        await message.edit(embed=embed_old)


async def calendar_move_member(client, user, user_msg, answer, message_cal):
    # GET CHANNEL & MESSAGE
    channel_cal_log = client.get_channel(int(config.get('calendar', 'cal_channel_log')))
    # LIST FOR FEEDBACK
    move_list = []
    # GET CAL INFO
    tag = get_cal_info(message_cal, 'day')
    datum = get_cal_info(message_cal, 'date')
    # EXECUTE ANSWER
    for member in user_msg.mentions:
        if not member.bot:
            await calendar_embed_answer(message_cal, member, str(answer), True)
            move_list.append(member.name + '#' + member.discriminator)

            # SEND ANSWER TO LOG CHANNEL
            # ACCEPT
            if answer == 'accept':
                await channel_cal_log.send(f'*{tag}*, *{datum}*: **{member.name}#{member.discriminator}** set to  '
                                           f'{emoji_accept} by *{user}*')
            # DECLINE
            if answer == 'decline':
                await channel_cal_log.send(f'*{tag}*, *{datum}*: **{member.name}#{member.discriminator}** set to  '
                                           f'{emoji_decline} by *{user}*')
            # ACCEPT -> DECLINE
            if answer == 'pending':
                await channel_cal_log.send(f'*{tag}*, *{datum}*: **{member.name}#{member.discriminator}** set to  '
                                           f'{emoji_pending} by *{user}*')

    # FEEDBACK
    if answer == 'accept':
        emoji = emoji_accept
    elif answer == 'decline':
        emoji = emoji_decline
    else:
        emoji = emoji_pending

    await user.send(f'Folgende Member wurden auf {emoji} gesetzt: **{", ".join(move_list)}**',
                    delete_after=10)
####


async def add_emojis(msg, *emojis):
    for emoji in emojis:
        await msg.add_reaction(emoji)


async def remove_emojis(msg, member, *emojis):
    for emoji in emojis:
        await msg.remove_reaction(emoji, member)
