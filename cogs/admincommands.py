#
import discord
from discord.ext import commands
#
from pkg.calendar.calendar import calendar_embed_answer
from pkg.ect.globals import lock_calendar, config, emoji_accept, emoji_decline, emoji_pending
from pkg.ect.get_stuff import get_cal_info


class AdminCommands(commands.Cog, name='Butter Commands'):

    def __init__(self, client):
        self.client = client

    @commands.command(hidden=True)
    @commands.is_owner()
    async def force(self, ctx, answer, msg_id):
        # NO VALID ANSWER
        if answer not in {'accept', 'decline', 'pending'}:
            await ctx.channel.send('Not a valid answer', delete_after=10)
            return
        # GET CHANNEL & MESSAGE
        channel_cal = self.client.get_channel(int(config.get('calendar', 'cal_channel')))
        channel_cal_log = self.client.get_channel(int(config.get('calendar', 'cal_channel_log')))
        message_cal = await channel_cal.fetch_message(int(msg_id))
        # LIST FOR FEEDBACK
        force_list = []
        # GET CAL INFO
        tag = get_cal_info(message_cal, 'day')
        datum = get_cal_info(message_cal, 'date')
        # EXECUTE ANSWER
        for member in ctx.message.mentions:
            if not member.bot:
                await calendar_embed_answer(lock_calendar, self.client, message_cal, member, str(answer), True)
                force_list.append(member.name)

                # SEND ANSWER TO LOG CHANNEL
                # ACCEPT
                if answer == 'accept':
                    await channel_cal_log.send(f'**{member.name}** set to **{tag}**, **{datum}**: '
                                               f'{emoji_accept} by *{ctx.author}*')
                # DECLINE
                if answer == 'decline':
                    await channel_cal_log.send(f'**{member.name}** set to **{tag}**, **{datum}**: '
                                               f'{emoji_decline} by *{ctx.author}*')
                # ACCEPT -> DECLINE
                if answer == 'pending':
                    await channel_cal_log.send(f'**{member.name}** set to **{tag}**, **{datum}**: '
                                               f'{emoji_pending} by *{ctx.author}*')

        # FEEDBACK
        if answer == 'accept':
            emoji = emoji_accept
        elif answer == 'decline':
            emoji = emoji_decline
        else:
            emoji = emoji_pending

        await ctx.author.send(f'Folgende Member wurden auf {emoji} gesetzt: **{", ".join(force_list)}**',
                              delete_after=10)

    @commands.command(name='act', hidden='True')
    @commands.is_owner()
    async def activity(self, ctx, actype, *msg):
        if actype == 'play':
            activity = discord.Activity(name=str(msg[0]), type=discord.ActivityType.playing)
        elif actype == 'stream':
            activity = discord.Activity(name=str(msg[0]), type=discord.ActivityType.streaming)
        elif actype == 'listen':
            activity = discord.Activity(name=str(msg[0]), type=discord.ActivityType.listening)
        elif actype == 'watch':
            activity = discord.Activity(name=str(msg[0]), type=discord.ActivityType.watching)
        elif actype == 'twitchstream':
            activity = discord.Streaming(name=str(msg[0]), url=str(msg[1]), type=discord.ActivityType.watching)
        else:
            activity = discord.Activity(name=None)

        await self.client.change_presence(activity=activity)

    @commands.command(hidden='True')
    @commands.is_owner()
    async def test(self, ctx):
        await ctx.send(f'[link with title](https://bots.ondiscord.xyz "title text!")')

    @commands.group(hidden='True',
                    invoke_without_command=True)
    @commands.is_owner()
    async def purge(self, ctx, num=100):
        await ctx.message.delete()
        deleted = await ctx.channel.purge(limit=num)

        if deleted:
            await ctx.send(f'Gelöschte Nachrichten: **{len(deleted)}**', delete_after=3)
        else:
            await ctx.send(f'Keine Nachrichten gefunden.', delete_after=3)

    @purge.command(hidden='True')
    async def user(self, ctx, num):
        if num.startswith('<'):
            num = 100

        await ctx.message.delete()

        msg_mentions = ctx.message.mentions

        def is_usr(msg):
            return msg.author in msg_mentions

        deleted = await ctx.channel.purge(limit=num, check=is_usr)

        if deleted:
            await ctx.send(f'Gelöschte Nachrichten von **{", ".join([member.name for member in msg_mentions])}: '
                           f'{len(deleted)}**',
                           delete_after=3)
        else:
            await ctx.send(f'Keine Nachrichten von {", ".join([member.name for member in msg_mentions])} gefunden.',
                           delete_after=3)

    @purge.command(hidden='True')
    async def bot(self, ctx, num=100):
        pass


def setup(client):
    client.add_cog(AdminCommands(client))
