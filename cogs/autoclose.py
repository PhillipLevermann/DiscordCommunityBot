#
from datetime import datetime
import pytz
#
from discord.ext import commands, tasks
#
from pkg.calendar.calendar import calendar_embed_close
from pkg.ect.get_stuff import get_cal_info
from pkg.ect.globals import config, lock_calendar, opened_icon, pleb_bot


#


class AutoClose(commands.Cog, name='KalendarAutoClose'):

    def __init__(self, client):
        self.client = client
        self.index = 0
        self.autoclose.start()

    def cog_unload(self):
        self.autoclose.cancel()

    @tasks.loop(minutes=15)
    async def autoclose(self):
        config.read_file(open('config.ini'))

        channel_cal = self.client.get_channel(config.getint('calendar', 'cal_channel'))
        cal_entrys = await channel_cal.history().flatten()

        print(f'AutoCloseCalendar: closing past events in {channel_cal}')

        if cal_entrys:
            for msg in cal_entrys:
                try:
                    if msg.author.id == pleb_bot \
                            and msg.embeds[0].type == 'rich' \
                            and msg.embeds[0].footer.icon_url == opened_icon:

                        datum = get_cal_info(msg, 'date')
                        zeit = get_cal_info(msg, 'time')
                        datum_zeit = datum + '_' + zeit

                        datetime_embed = datetime.strptime(datum_zeit, '%d.%m.%y_%H:%M')

                        datetime_now = datetime.now(pytz.timezone('Europe/Berlin')).replace(tzinfo=None)

                        if datetime_embed < datetime_now:
                            await calendar_embed_close(lock_calendar, msg)
                except:
                    pass
        print(f'AutoCloseCalendar: all past events in {channel_cal} closed')

    @autoclose.before_loop
    async def before_autoclose(self):
        await self.client.wait_until_ready()


def setup(client):
    client.add_cog(AutoClose(client))
