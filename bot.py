#
import discord
from discord.ext import commands
#
from pkg.ect.globals import config

intents = discord.Intents.default()
intents.members = True

client = commands.Bot(command_prefix='.', owner_id=0, intents=intents)
config.read_file(open('config.ini'))

with open('TOKEN', 'r') as file:
    TOKEN = file.read()


@client.command(name='load', hidden=True)
@commands.is_owner()
async def load(ctx, extension):
    client.load_extension(f'cogs.{extension}')

    await ctx.send(f'Extension **{extension}** loaded.', delete_after=3)
    await ctx.message.delete()


@client.command(name='unload', hidden=True)
@commands.is_owner()
async def unload(ctx, extension):
    client.unload_extension(f'cogs.{extension}')

    await ctx.send(f'Extension **{extension}** unloaded.', delete_after=3)
    await ctx.message.delete()


@client.command(name='reload', hidden=True)
@commands.is_owner()
async def reload(ctx, extension):
    client.unload_extension(f'cogs.{extension}')
    client.load_extension(f'cogs.{extension}')

    await ctx.send(f'Extension **{extension}** reloaded.', delete_after=3)
    await ctx.message.delete()


@client.event
async def on_ready():
    print('Bot is ready!')
    await client.change_presence(activity=discord.Activity(name="Portfolio Demo", type=discord.ActivityType.playing))


@client.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send('Missing Argument')

# LOAD COGS
client.load_extension('cogs.calendar')
client.load_extension('cogs.settings')
client.load_extension('cogs.autoclose')
client.load_extension('cogs.plebcommands')
client.load_extension('cogs.admincommands')
client.load_extension('cogs.polls')


client.run(TOKEN)
