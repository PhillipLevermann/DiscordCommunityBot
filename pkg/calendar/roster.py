import asyncio

import gspread
import gspread.utils
from oauth2client.service_account import ServiceAccountCredentials

scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
         "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name('creds_PlebBotDatabase.json', scope)
gspread_client = gspread.authorize(creds)

ssheet = gspread_client.open_by_key('1eZAdxsiZBf3grTqsP9807js6tOsIXyk_-SbQqRvWouA')

roster_sheet = ssheet.worksheet('roster')
current_roster = roster_sheet.get_all_records()

cal_sheet = ssheet.worksheet('Kalender')

cal_sheet_log = ssheet.worksheet('Kalender Log')

cal_sheet_calendar_archive = ssheet.worksheet('Kalender Archiv')

# OLD CAL FOR COMPARE
list_cal_old = cal_sheet.get_all_records()

dic_color = {
    'dark_grey': {"red": 0.26, "green": 0.26, "blue": 0.26},
    'light_green': {"red": 0.66, "green": 0.82, "blue": 0.44},
    'dark_red': {"red": 0.6, "green": 0.0, "blue": 0.0},
    'light_red': {"red": 1.0, "green": 0.5, "blue": 0.5},
    'light_orange': {"red": 1.0, "green": 0.75, "blue": 0.4},
    'light_yellow': {"red": 1.0, "green": 1.0, "blue": 0.5}
}

dic_col = {
    'Tag': 2,
    'Datum': 3,
    'Zeit': 4,
    'Name': 5,
    'Beschreibung': 6,
    'Status': 7,
    'Ping': 8,
    'Löschen': 10,
    'Raider': 11,
    'Antwort': 13,
    'MSG_ID': 14
}

cal_sheet_log_lock = asyncio.Lock()
cal_sheet_calendar_archive_lock = asyncio.Lock()
roster_sheet_lock = asyncio.Lock()


def empty(x):
    if x == '':
        return True
    else:
        return False


class Raider:
    def __init__(self, d_id, name, klasse, r_main, r_off, trial):
        self.name = name
        self.d_id = d_id
        self.klasse = klasse
        self.r_main = r_main
        self.r_off = r_off
        self.trial = trial


async def update_roster():
    global current_roster
    current_roster = roster_sheet.get_all_records()


async def get_roster_id():
    with await roster_sheet_lock:
        upd_roster = {}
        for raider in current_roster:
            d_id = raider.get('Discord ID')
            klasse = raider.get('Klasse')
            name = raider.get('Name')
            r_main = raider.get('Rolle Main')
            r_off = raider.get('Rolle Off')
            trial = raider.get('Trial')

            member = Raider(d_id, name, klasse, r_main, r_off, trial)
            upd_roster[d_id] = member

    return upd_roster


async def get_roster_name():
    with await roster_sheet_lock:
        upd_roster = {}
        for raider in current_roster:
            d_id = raider.get('Discord ID')
            klasse = raider.get('Klasse')
            name = raider.get('Name')
            r_main = raider.get('Rolle Main')
            r_off = raider.get('Rolle Off')
            trial = raider.get('Trial')

            member = Raider(d_id, name, klasse, r_main, r_off, trial)
            upd_roster[name] = member

    return upd_roster


async def cal_pull_sheetdata():
    global list_cal_old
    list_cal_recent = cal_sheet.get_all_records()

    list_cal_changes = []

    list_cal_new = []
    list_cal_change = []

    for entry in list_cal_recent:
        if entry in list_cal_old:
            pass
        else:
            list_cal_changes.append(entry)

    for entry in list_cal_changes:
        # UNPOSTED (NO ID)
        if entry.get('MSG_ID') == '':
            # POST
            if '' not in (entry.get('Datum'), entry.get('Zeit'), entry.get('Name')) and entry.get('Status') == 'Offen':
                list_cal_new.append(entry)
            # PASS
            else:
                cal_set_bg(entry.get('Row'), 'Status', 'light_yellow')
                cal_set_bg(entry.get('Row'), 'Tag', 'light_yellow')
        # POSTED (WITH ID)
        else:
            # EDIT
            list_cal_change.append(entry)

    # END
    list_cal_old = list_cal_recent

    return list_cal_new, list_cal_change


def cal_set_font_color(row, col, color):

    a1_cell = gspread.utils.rowcol_to_a1(row, dic_col.get(col))

    cal_sheet.format(a1_cell, {"textFormat": {"foregroundColor": dic_color.get(color),
                                              "fontSize": 18
                                              }})


def cal_set_bg(row, col, color):

    a1_cell = gspread.utils.rowcol_to_a1(row, dic_col.get(col))

    cal_sheet.format(a1_cell, {"backgroundColor": dic_color.get(color)})


def cal_set_cell(row, col, value):

    cal_sheet.update_cell(row, dic_col.get(col), value)


def cal_delete_row(row):
    cal_sheet.delete_row(row)


async def cal_log_insert_row(row):
    with await cal_sheet_log_lock:
        cal_sheet_log.insert_row(row, 2)


async def cal_archive_insert(row):
    with await cal_sheet_calendar_archive_lock:
        cal_sheet_calendar_archive.insert_row(row, 3)
