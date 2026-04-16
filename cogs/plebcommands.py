#
from discord.ext import commands
import pyshorteners
#
from pkg.ect.globals import config

alias_bewerbung = ['bewerbungen', 'recruitment']
alias_kummerkasten = ['feedback']

class PlebCommands(commands.Cog, name='Community Commands'):

    def __init__(self, client):
        self.client = client

    @commands.command(help="Löscht Bot DM's")
    async def cleardm(self, ctx):
        messages = await ctx.message.author.history().flatten()

        for msg in messages:
            if msg.author == self.client.user:
                await msg.delete()

        await ctx.message.delete()

    @commands.command(aliases=alias_kummerkasten)
    async def kummerkasten(self, ctx):
        config.read_file(open('config.ini'))
        long_link = config.get('links', 'kummerkasten')

        try:
            await ctx.channel.send(pyshorteners.Shortener().tinyurl.short(long_link))
        except:
            await ctx.channel.send('Uff, irgendetwas stimmt mit dem gespeicherten Link nicht.')

    @commands.command(aliases=alias_bewerbung)
    async def bewerbung(self, ctx):
        config.read_file(open('config.ini'))
        long_link = config.get('links', 'bewerbung')

        try:
            await ctx.channel.send(pyshorteners.Shortener().tinyurl.short(long_link))
        except:
            await ctx.channel.send('Uff, irgendetwas stimmt mit dem gespeicherten Link nicht.')

    @commands.command()
    async def website(self, ctx):
        config.read_file(open('config.ini'))
        long_link = config.get('links', 'website')

        await ctx.channel.send(f'<{long_link}>')


def setup(client):
    client.add_cog(PlebCommands(client))
