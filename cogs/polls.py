#
import discord
from discord.ext import commands
#
from random import randint
#
from pkg.calendar.calendar import add_emojis
from pkg.ect.globals import config, logo_cp, emoji_r_tank, emoji_r_heal, emoji_r_dd, pleb_bot, propag


class Polls(commands.Cog, name='ClassPolls'):

    def __init__(self, client):
        self.client = client

    @commands.command(invoke_without_command=True, ignore_extra=False)
    async def rolepoll(self, ctx):
        poll_embed = discord.Embed(title='Rollenumfrage für Shadowlands',
                                   description=f'Vorläufige (**unverbindliche**) Umfrage um einen Überblick zu '
                                               f'verschaffen.\n\n'
                                               f'*Ihr könnt mehere Rollen angeben falls ihr euch noch nicht sicher '
                                               f'seid.*\n',
                                   color=discord.Colour.dark_red())

        poll_embed.set_author(name='Community Bot', url=config.get('links', 'website'), icon_url=logo_cp)
        poll_embed.set_footer(text=f'RolePoll')

        poll_embed.add_field(name='\u200b', value='\u200b', inline=False)
        poll_embed.add_field(name=f'{emoji_r_tank} Tanks: 0', value='\u200b', inline=True)
        poll_embed.add_field(name=f'{emoji_r_heal} Tanks: 0', value='\u200b', inline=True)
        poll_embed.add_field(name=f'{emoji_r_dd} Tanks: 0', value='\u200b', inline=True)

        embed_sent = await ctx.channel.send(embed=poll_embed)

        await add_emojis(embed_sent, emoji_r_tank, emoji_r_heal, emoji_r_dd)

    @commands.command(invoke_without_command=True, ignore_extra=False)
    async def propaganda(self, ctx):

        pick = randint(0, len(propag)-1)

        await ctx.channel.send(f'**Friendly reminder!**\n {propag[pick]}')

        await ctx.message.delete()

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        channel = self.client.get_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)
        user = self.client.get_user(payload.user_id)

        if message.author.id == pleb_bot and \
                message.embeds[0].type == 'rich' and \
                message.embeds[0].footer.text == 'RolePoll':

            tanks = 0
            heals = 0
            dds = 0

            if str(payload.emoji) in {emoji_r_tank, emoji_r_heal, emoji_r_dd}:
                for reaction in message.reactions:
                    if str(reaction.emoji) == emoji_r_tank:
                        tanks = reaction.count - 1
                    if str(reaction.emoji) == emoji_r_heal:
                        heals = reaction.count - 1
                    if str(reaction.emoji) == emoji_r_dd:
                        dds = reaction.count - 1
            else:
                await message.remove_reaction(payload.emoji, user)
                return

            poll_old = message.embeds[0]

            poll_old.set_field_at(1, name=f'{emoji_r_tank} Tanks: {tanks}', value='\u200b', inline=True)
            poll_old.set_field_at(2, name=f'{emoji_r_heal} Heals: {heals}', value='\u200b', inline=True)
            poll_old.set_field_at(3, name=f'{emoji_r_dd} DDs: {dds}', value='\u200b', inline=True)

            await message.edit(embed=poll_old)

    @commands.Cog.listener()
    async def on_raw_reaction_remove(self, payload):
        channel = self.client.get_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)
        user = self.client.get_user(payload.user_id)

        if message.author.id == pleb_bot and \
                message.embeds[0].type == 'rich' and \
                message.embeds[0].footer.text == 'RolePoll':

            tanks = 0
            heals = 0
            dds = 0

            if str(payload.emoji) in {emoji_r_tank, emoji_r_heal, emoji_r_dd}:
                for reaction in message.reactions:
                    if str(reaction.emoji) == emoji_r_tank:
                        tanks = reaction.count - 1
                    if str(reaction.emoji) == emoji_r_heal:
                        heals = reaction.count - 1
                    if str(reaction.emoji) == emoji_r_dd:
                        dds = reaction.count - 1

            poll_old = message.embeds[0]

            poll_old.set_field_at(1, name=f'{emoji_r_tank} Tanks: **{tanks}**', value='\u200b', inline=True)
            poll_old.set_field_at(2, name=f'{emoji_r_heal} Heals: **{heals}**', value='\u200b', inline=True)
            poll_old.set_field_at(3, name=f'{emoji_r_dd} DDs: **{dds}**', value='\u200b', inline=True)

            await message.edit(embed=poll_old)


def setup(client):
    client.add_cog(Polls(client))
