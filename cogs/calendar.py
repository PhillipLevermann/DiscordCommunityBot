#
import aiohttp
from discord import Webhook, AsyncWebhookAdapter
from discord.ext import commands, tasks
#
from pkg.calendar.calendar import *
from pkg.calendar.roster import cal_pull_sheetdata, cal_set_font_color, cal_set_cell, cal_set_bg, empty
from pkg.ect.globals import config, opened_icon

lock_calpostrefresh = asyncio.Lock()


class Calendar(commands.Cog, name='Kalendar (A)'):

    def __init__(self, client):
        self.client = client
        self.calpostrefresh.start()

    def cog_unload(self):
        self.calpostrefresh.cancel()

    @tasks.loop(seconds=20)
    async def calpostrefresh(self):

        with await lock_calpostrefresh:
            print('\nchecking calendar sheet...')
            list_new, list_change = await cal_pull_sheetdata()

            # CAL NEW
            for entry in list_new:

                posted = await calendar_embed_create(
                    self,
                    str(entry.get('Datum')),
                    str(entry.get('Zeit')),
                    str(entry.get('Name')),
                    str(entry.get('Beschreibung')) + '\n'
                )

                # WRITE ID
                cal_set_cell(entry.get('Row'), 'MSG_ID', str(posted.id))
                cal_set_bg(entry.get('Row'), 'Tag', 'light_green')

            # CAL EDIT
            for entry in list_change:

                channel = self.client.get_channel(int(config.get('calendar', 'cal_channel')))
                message = await channel.fetch_message(entry.get('MSG_ID'))

                # MOVE MEMBER
                if entry.get('Raider') != '' and entry.get('Antwort') != '':
                    dic_answer = {
                        '✔️': 'accept',
                        '❌': 'decline',
                        '⌛': 'pending',
                        '🗑️': 'delete'
                    }

                    roster = await get_roster_name()
                    raider = roster.get(entry.get('Raider'))

                    await calendar_embed_answer(message, raider.d_id, dic_answer.get(entry.get('Antwort')), True)

                    cal_set_cell(entry.get('Row'), 'Raider', '')
                    cal_set_cell(entry.get('Row'), 'Antwort', '')

                # OPEN IF CLOSE
                if entry.get('Status') == 'Offen' and cal_is_closed(message):
                    print('Offen IF CLOSE')
                    await calendar_embed_open(message)
                    cal_set_bg(entry.get('Row'), 'Tag', 'light_green')

                # OPEN IF ABORT
                elif entry.get('Status') == 'Offen' and cal_is_aborted(message):
                    print('OPEN IF ABORT')
        if entry.get('Name') == 'EVENT CANCELED':
            cal_set_cell(entry.get('Row'), 'Status', 'Canceled')
                    else:
                        await calendar_embed_open(message)
                        cal_set_bg(entry.get('Row'), 'Tag', 'light_green')

                # CLOSE IF OPEN
                elif entry.get('Status') == 'Geschlossen' and cal_is_openend(message):
                    print('CLOSE IF OPEN')
                    await calendar_embed_close(message)
                    cal_set_bg(entry.get('Row'), 'Tag', 'light_orange')

                # ABORT IF OPEN/CLOSED
        elif entry.get('Status') == 'Canceled' and (cal_is_openend(message) or cal_is_closed(message)):
                    print('ABORT IF OPEN/CLOSED')
                    await calendar_embed_abort(message)
            cal_set_cell(entry.get('Row'), 'Name', 'EVENT CANCELED')
                    cal_set_bg(entry.get('Row'), 'Tag', 'light_red')

                # EDIT IF NOT EMPTY
                if not empty(entry.get('Datum') and entry.get('Zeit') and entry.get('Name')):
                    print('EDITING....')
                    await calendar_embed_edit(message, entry.get('Datum'), entry.get('Zeit'),
                                              entry.get('Name'), entry.get('Beschreibung'))

                # PING
                if gspread_bool(entry.get('Ping')) and not empty(entry.get('MSG_ID')):
                    print('PING..')
                    await calendar_ping(message, entry.get('Beschreibung'))
                    cal_set_cell(entry.get('Row'), 'Ping', 'FALSE')
                else:
                    cal_set_cell(entry.get('Row'), 'Ping', 'FALSE')

                # DELETE
                if gspread_bool(entry.get('Löschen')):
                    await cal_archive(message)
                    await message.delete()
                    await cal_del_lock(entry.get('MSG_ID'))
                    cal_set_cell(entry.get('Row'), 'MSG_ID', '')
                    cal_set_cell(entry.get('Row'), 'Datum', '')
                    cal_set_cell(entry.get('Row'), 'Zeit', '19:00')
                    cal_set_cell(entry.get('Row'), 'Name', '')
                    cal_set_cell(entry.get('Row'), 'Beschreibung', '')
                    cal_set_cell(entry.get('Row'), 'Status', '')
                    cal_set_bg(entry.get('Row'), 'Status', 'light_yellow')
                    cal_set_cell(entry.get('Row'), 'Löschen', 'FALSE')
                    cal_set_bg(entry.get('Row'), 'Tag', 'light_yellow')

    @calpostrefresh.before_loop
    async def before_calpostrefresh(self):
        await self.client.wait_until_ready()

    @commands.command(help='Legt den aktuellen Channel als Kalendar fest')
    async def kalender(self, ctx):

        config.read_file(open('config.ini'))

        config.set('calendar', 'cal_channel', str(ctx.channel.id))

        await ctx.send(f'**{self.client.get_channel(int(config.get("calendar", "cal_channel"))).name}'
                       f'** wurde als Kalendar Channel festgelegt.', delete_after=10)

        with open('config.ini', 'w') as f:
            config.write(f)

        await ctx.message.delete()

    @commands.command(help='Legt den aktuellen Channel als Kalendar Log fest')
    async def kalenderlog(self, ctx):

        config.read_file(open('config.ini'))

        config.set('calendar', 'cal_channel_log', str(ctx.channel.id))

        await ctx.send(f'Channel **'
                       f'{self.client.get_channel(int(config.get("calendar", "cal_channel_log"))).name}'
                       f'** was set to **calendar log** channel.', delete_after=10)

        with open('config.ini', 'w') as f:
            config.write(f)

        await ctx.message.delete()

    @commands.group(help='Kalendar Update nach connect/reconnect (an/aus)')
    async def autoupdate(self, ctx, cmd=None):

        if cmd is None:
            await ctx.message.delete()
            await ctx.channel.send(f'Kalendar Update nach connect/reconnect *an* oder *aus* schalten',
                                   delete_after=10)
            return

        config.read_file(open('config.ini'))
        old_set = config.getboolean('calendar', 'autoupdate')

        if cmd in {'an', 'on'}:
            if old_set:
                await ctx.message.delete()
                await ctx.channel.send(f'Auto Update ist bereits **an**.', delete_after=10)
                return

            config.set('calendar', 'autoupdate', 'True')

        elif cmd in {'aus', 'off'}:
            if not old_set:
                await ctx.message.delete()
                await ctx.channel.send(f'Auto Update ist bereits **aus**.', delete_after=10)
                return

            config.set('calendar', 'autoupdate', 'False')

        else:
            await ctx.message.delete()
            await ctx.channel.send(f'Ungültiger Befehl. **an** oder **aus** eingeben', delete_after=10)
            return

        await ctx.send(f'Kalendar Update wurde auf **{cmd}** gesetzt.', delete_after=6)

        with open('config.ini', 'w') as f:
            config.write(f)

        await ctx.message.delete()

    @commands.Cog.listener()
    async def on_ready(self):
        config.read_file(open('config.ini'))

        execute = config.get('calendar', 'autoupdate')
        if execute == 'False':
            return

        channel_cal = self.client.get_channel(int(config.get('calendar', 'cal_channel')))
        cal_entrys = await channel_cal.history().flatten()

        print(f'Calendar: updating pending reactions')

        if cal_entrys:
            for msg in cal_entrys:
                if msg.author.id == pleb_bot and msg.embeds:
                    if msg.embeds[0].footer.icon_url == opened_icon:
                        for reaction in msg.reactions:

                            # REACTION = ACCEPT
                            if str(reaction.emoji) == emoji_accept:
                                list_users = await reaction.users().flatten()
                                for user in list_users:
                                    if not user.bot:
                                        await calendar_embed_answer(msg, user, 'accept',
                                                                    False)
                                        await msg.remove_reaction(reaction.emoji, user)

                            # REACTION = DECLINE
                            if str(reaction.emoji) == str(emoji_decline):
                                list_users = await reaction.users().flatten()
                                for user in list_users:
                                    if not user.bot:
                                        await calendar_embed_answer(msg, user, 'decline',
                                                                    False)
                                        await msg.remove_reaction(reaction.emoji, user)

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        config.read_file(open('config.ini'))
        # FILTER CHANNEL + BOT
        if payload.channel_id != int(config.get('calendar', 'cal_channel')) \
                or payload.member.bot:
            return

        channel = self.client.get_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)
        user = self.client.get_user(payload.user_id)

        # ACCEPT
        async def react_accept():
            await calendar_embed_answer(message, int(user.id), 'accept', False)
            await message.remove_reaction(payload.emoji, user)

        # DECLINE
        async def react_decline():
            await calendar_embed_answer(message, int(user.id), 'decline', False)
            await message.remove_reaction(payload.emoji, user)

        # INVALID
        async def react_invalid():
            await message.remove_reaction(payload.emoji, user)
            return

        # REACTION SWITCH
        switch_react = {
            emoji_accept: react_accept,
            emoji_decline: react_decline
        }

        input_react = switch_react.get(str(payload.emoji), react_invalid)
        await input_react()

    @kalender.error
    async def calendar_error(self, ctx, error):
        await ctx.message.delete()
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.channel.send(f'Argument fehlt!', delete_after=10)
        if isinstance(error, commands.TooManyArguments):
            await ctx.channel.send(f'Zu viele Argumente. Zusammenhängende Argumente in Anführungszeichen setzen.\n'
                                   f'Beispiel: "Das ist die Beschreibung mit Leerzeichen"',
                                   delete_after=20)
        if isinstance(error, commands.CommandInvokeError):
            await ctx.channel.send(f'Überprüfe den Befehl und versuch es nochmal.',
                                   delete_after=20)


def setup(client):
    client.add_cog(Calendar(client))
