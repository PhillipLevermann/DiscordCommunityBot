#

from pkg.ect.globals import config


def config_list_set(section, option, inputlist):
    newlist = ','.join(inputlist)

    config.set(section, option, newlist)

    with open('config.ini', 'w') as f:
        config.write(f)


def config_list_add(section, option, role_id):
    config.read_file(open('config.ini'))

    role_list = config.get('admin', 'admin_roles').split(',')

    if role_list[0] == '' and role_list:
        role_list.remove('')

    role_list.append(role_id)

    config.set(section,
               option,
               ','.join(list(dict.fromkeys(role_list))))

    with open('config.ini', 'w') as f:
        config.write(f)


def config_list_remove(section, option, role_id):
    config.read_file(open('config.ini'))

    role_list = config.get('admin', 'admin_roles').split(',')

    if role_id in role_list:
        role_list.remove(role_id)
    else:
        return False

    config.set(section,
               option,
               ','.join(list(dict.fromkeys(role_list))))

    with open('config.ini', 'w') as f:
        config.write(f)

    return True
