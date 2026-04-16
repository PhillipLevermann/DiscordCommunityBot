#
import discord
from discord.ext import commands
#

from pkg.config.config_mod import *
from pkg.ect.globals import config


class Settings(commands.Cog, name='Settings (A)'):

    def __init__(self, client):
        self.client = client

    @commands.group( help='Einstellen der Admin Rollen')
    @commands.has_guild_permissions(manage_messages=True)
    async def admin(self, ctx):

        if ctx.invoked_subcommand is None:
            config.read_file(open('config.ini'))

            role_names = []
            id_list = config.get('admin', 'admin_roles').split(',')
            for role_id in id_list:
                role_name = ctx.guild.get_role(int(role_id)).name
                role_names.append(role_name)

            await ctx.message.delete()
            await ctx.send(f'Kein Befehl gefunden. Benutze **set**, **add** oder **remove**.\n'
                           f'Derzeitige Admin Rolle(n): '
                           f'**{", ".join(role_names)}**',
                           delete_after=10)

    @admin.command( help='"Rollenname1" "Rollenname2" "..."')
    async def set(self, ctx, *cmd):
        roles_id = []

        for role in cmd:
            if role not in [roles.name for roles in ctx.guild.roles]:
                await ctx.message.delete()
                await ctx.send(f'Rolle mit dem Namen **'
                               f'{role}'
                               f'** wurde nicht gefunden.',
                               delete_after=6)
                return

            grole = discord.utils.get(ctx.guild.roles, name=role)
            roles_id.append(str(grole.id))

        config.read_file(open('config.ini'))
        config_list_set('admin', 'admin_roles', roles_id)

        await ctx.message.delete()
        await ctx.send(f'Role(s) **'
                       f'{", ".join([role for role in cmd])}'
                       f'** set as admin!',
                       delete_after=6)

    @admin.command(help='"Rollenname"')
    async def add(self, ctx, role=None):
        if not role:
            await ctx.message.delete()
            await ctx.send(f'Rolename missing!',
                           delete_after=6)
            return

        if role not in [roles.name for roles in ctx.guild.roles]:
            await ctx.message.delete()
            await ctx.send(f'Rolename **{role}** not found. Check spelling.',
                           delete_after=6)
            return

        role_obj = discord.utils.get(ctx.guild.roles, name=role)

        config.read_file(open('config.ini'))
        config_list_add('admin', 'admin_roles', str(role_obj.id))

        await ctx.message.delete()
        await ctx.send(f'Role **{role_obj.name}** added to admin roles!',
                       delete_after=6)

    @admin.command(help='"Rollenname"')
    async def remove(self, ctx, role=None):
        if not role:
            await ctx.message.delete()
            await ctx.send(f'Rolename missing!',
                           delete_after=6)
            return

        if role not in [roles.name for roles in ctx.guild.roles]:
            await ctx.message.delete()
            await ctx.send(f'Rolename **'
                           f'{role}'
                           f'** not found. Check spelling.',
                           delete_after=6)
            return

        role_obj = discord.utils.get(ctx.guild.roles, name=role)

        if not config_list_remove('admin', 'admin_roles', str(role_obj.id)):
            await ctx.send(f'Role **'
                           f'{role}'
                           f'** is not an admin role!',
                           delete_after=6)

        await ctx.message.delete()
        await ctx.send(f'Role **'
                       f'{role}'
                       f'** removed from admin roles!',
                       delete_after=6)

    @commands.group( help='Einstellen der Kalendar Rollen')
    @commands.has_guild_permissions(manage_messages=True)
    async def rollen(self, ctx):
        if ctx.invoked_subcommand is None:
            await ctx.channel.send('<Kalendarrolle> <Discordrolle>', delete_after=10)
            await ctx.message.delete()

    @rollen.command( help='"Rollenname"')
    async def tank(self, ctx, role):
        # READ CONFIG
        config.read_file(open('config.ini'))
        # SEARCH FOR ROLE IN GUILD
        if role not in [roles.name for roles in ctx.guild.roles]:
            await ctx.message.delete()
            await ctx.send(f'Rolle mit dem Namen '
                           f'**{role}**'
                           f' wurde nicht gefunden.',
                           delete_after=6)
            return
        # GET ID
        grole = discord.utils.get(ctx.guild.roles, name=role)
        config.set('calendar', 'role_id_tank', str(grole.id))
        # WRITE
        with open('config.ini', 'w') as f:
            config.write(f)
        # CONFIRM MSG
        await ctx.channel.send(f'Rolle **{role}** wurd als **Tank Rolle** festgelegt.', delete_after=10)
        await ctx.message.delete()

    @rollen.command(help='"Rollenname"')
    async def offtank(self, ctx, role):
        # READ CONFIG
        config.read_file(open('config.ini'))
        # SEARCH FOR ROLE IN GUILD
        if role not in [roles.name for roles in ctx.guild.roles]:
            await ctx.message.delete()
            await ctx.send(f'Rolle mit dem Namen '
                           f'**{role}**'
                           f' wurde nicht gefunden.',
                           delete_after=6)
            return
        # GET ID
        grole = discord.utils.get(ctx.guild.roles, name=role)
        config.set('calendar', 'role_id_off_tank', str(grole.id))
        # WRITE
        with open('config.ini', 'w') as f:
            config.write(f)
        # CONFIRM MSG
        await ctx.channel.send(f'Rolle **{role}** wurd als **Off-Tank Rolle** festgelegt.', delete_after=10)
        await ctx.message.delete()

    @rollen.command(help='"Rollenname"')
    async def heal(self, ctx, role):
        # READ CONFIG
        config.read_file(open('config.ini'))
        # SEARCH FOR ROLE IN GUILD
        if role not in [roles.name for roles in ctx.guild.roles]:
            await ctx.message.delete()
            await ctx.send(f'Rolle mit dem Namen '
                           f'**{role}**'
                           f' wurde nicht gefunden.',
                           delete_after=6)
            return
        # GET ID
        grole = discord.utils.get(ctx.guild.roles, name=role)
        config.set('calendar', 'role_id_heal', str(grole.id))
        # WRITE
        with open('config.ini', 'w') as f:
            config.write(f)
        # CONFIRM MSG
        await ctx.channel.send(f'Rolle **{role}** wurd als **Heal Rolle** festgelegt.', delete_after=10)
        await ctx.message.delete()

    @rollen.command(help='"Rollenname"')
    async def offheal(self, ctx, role):
        # READ CONFIG
        config.read_file(open('config.ini'))
        # SEARCH FOR ROLE IN GUILD
        if role not in [roles.name for roles in ctx.guild.roles]:
            await ctx.message.delete()
            await ctx.send(f'Rolle mit dem Namen '
                           f'**{role}**'
                           f' wurde nicht gefunden.',
                           delete_after=6)
            return
        # GET ID
        grole = discord.utils.get(ctx.guild.roles, name=role)
        config.set('calendar', 'role_id_off_heal', str(grole.id))
        # WRITE
        with open('config.ini', 'w') as f:
            config.write(f)
        # CONFIRM MSG
        await ctx.channel.send(f'Rolle **{role}** wurd als **Off-Heal Rolle** festgelegt.', delete_after=10)
        await ctx.message.delete()

    @rollen.command(help='"Rollenname"')
    async def dd(self, ctx, role):
        # READ CONFIG
        config.read_file(open('config.ini'))
        # SEARCH FOR ROLE IN GUILD
        if role not in [roles.name for roles in ctx.guild.roles]:
            await ctx.message.delete()
            await ctx.send(f'Rolle mit dem Namen '
                           f'**{role}**'
                           f' wurde nicht gefunden.',
                           delete_after=6)
            return
        # GET ID
        grole = discord.utils.get(ctx.guild.roles, name=role)
        config.set('calendar', 'role_id_dd', str(grole.id))
        # WRITE
        with open('config.ini', 'w') as f:
            config.write(f)
        # CONFIRM MSG
        await ctx.channel.send(f'Rolle **{role}** wurd als **DD Rolle** festgelegt.', delete_after=10)
        await ctx.message.delete()

    @rollen.command(help='"Rollenname"')
    async def offdd(self, ctx, role):
        # READ CONFIG
        config.read_file(open('config.ini'))
        # SEARCH FOR ROLE IN GUILD
        if role not in [roles.name for roles in ctx.guild.roles]:
            await ctx.message.delete()
            await ctx.send(f'Rolle mit dem Namen '
                           f'**{role}**'
                           f' wurde nicht gefunden.',
                           delete_after=6)
            return
        # GET ID
        grole = discord.utils.get(ctx.guild.roles, name=role)
        config.set('calendar', 'role_id_off_dd', str(grole.id))
        # WRITE
        with open('config.ini', 'w') as f:
            config.write(f)
        # CONFIRM MSG
        await ctx.channel.send(f'Rolle **{role}** wurd als **Off-DD Rolle** festgelegt.', delete_after=10)
        await ctx.message.delete()

    @rollen.command(help='"Rollenname"')
    async def trial(self, ctx, role):
        # READ CONFIG
        config.read_file(open('config.ini'))
        # SEARCH FOR ROLE IN GUILD
        if role not in [roles.name for roles in ctx.guild.roles]:
            await ctx.message.delete()
            await ctx.send(f'Rolle mit dem Namen '
                           f'**{role}**'
                           f' wurde nicht gefunden.',
                           delete_after=6)
            return
        # GET ID
        grole = discord.utils.get(ctx.guild.roles, name=role)
        config.set('calendar', 'role_id_trial', str(grole.id))
        # WRITE
        with open('config.ini', 'w') as f:
            config.write(f)
        # CONFIRM MSG
        await ctx.channel.send(f'Rolle **{role}** wurd als **Trial** festgelegt.', delete_after=10)
        await ctx.message.delete()

    @commands.command(help='Neue Links für Bewerbung,ect. speichern ')
    @commands.has_guild_permissions(manage_messages=True)
    async def setlink(self, ctx, name, new_link):
        await ctx.message.delete()
        config.read_file(open('config.ini'))

        if not config.has_option('links', name):
            await ctx.channel.send(f'Für **{name}** wird kein Link gespeichert!', delete_after=10)
            return

        old_link = config.get('links', name)

        if old_link == new_link:
            await ctx.channel.send('Der Link ist bereits gespeichert...', delete_after=10)
        else:
            config.set('links', name, new_link)

            with open('config.ini', 'w') as f:
                config.write(f)

            await ctx.send(f'Neuer Link für **{name}** wurde gespeichert!', delete_after=6)

    # @rollen.error
    # async def rollen_error(self, ctx, error):
    #     if isinstance(error, commands.MissingRequiredArgument):
    #         await ctx.channel.send('Rollenname fehlt!', delete_after=10)


def setup(client):
    client.add_cog(Settings(client))
