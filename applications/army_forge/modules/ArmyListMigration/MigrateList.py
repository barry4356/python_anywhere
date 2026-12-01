from ArmyBookUtils.Utils import book_name_to_json_name, add_unit_to_list
from ArmyListUtils.Utils import calculate_unit_price

'''
Takes an army list and recreates it based on a different army book.
Optionally takes override list
    (key:value where key is old keyword and value is new keyword to use in new list)
'''
def listToArmyBook(armyList, armyBook, bookName, overrides=None):
    army_book_json = book_name_to_json_name(bookName)
    new_army_list = {
        "Units": {},
        "ArmyBook": army_book_json,
        "Price": 0,
        "Revision": armyBook['Revision'],
        "campaign_filter": False
    }
    for uuid in armyList["Units"].keys():
        unit = armyList["Units"][uuid]
        if overrides and unit["unit_type"] in overrides.keys():
            unittype = overrides[unit["unit_type"]]
        else:
            unittype = unit["unit_type"]
        #Add empty units to our new army list (no campaign XP, no upgrades)
        add_unit_to_list(new_army_list, armyBook, unittype, unitname=unit["name"], unit_uuid=uuid)
        new_unit = new_army_list["Units"][uuid]
        #Look at each upgrade and see if they apply to the new Army List; if so, mark the upgrade as selected
        for upgrade in unit["upgrades"]:
            for choice in upgrade["choices"]:
                if choice["selected"]:
                    choicename = choice["name"]
                    if overrides and choicename in overrides.keys():
                        choicename = overrides[choicename]
                    for new_upgrade in new_unit["upgrades"]:
                        for new_choice in new_upgrade["choices"]:
                            if new_choice['name'] == choicename:
                                new_choice["selected"] = True
        #Copy Campaign XP and check each campaign upgrade to see if they apply to new army list
        new_unit['campaign_xp'] = unit['campaign_xp']
        if 'campaign_traits' in unit and 'campaign_traits' in new_unit:
            for trait in unit['campaign_traits']:
                traitname = trait
                if overrides and trait in overrides.keys():
                    traitname = overrides[trait]
                if traitname in new_unit['campaign_traits'] and unit['campaign_traits'][traitname]:
                    new_unit['campaign_traits'][traitname] = True
        if 'campaign_injuries' in unit and 'campaign_injuries' in new_unit:
            for injury in unit['campaign_injuries']:
                traitname = injury
                if overrides and injury in overrides.keys():
                    traitname = overrides[injury]
                if traitname in new_unit['campaign_injuries'] and unit['campaign_injuries'][traitname]:
                    new_unit['campaign_injuries'][traitname] = True
        if 'campaign_talents' in unit and 'campaign_talents' in new_unit:
            for talent in unit['campaign_talents']:
                traitname = talent
                if overrides and talent in overrides.keys():
                    traitname = overrides[talent]
                if traitname in new_unit['campaign_talents'] and unit['campaign_talents'][traitname]:
                    new_unit['campaign_talents'][traitname] = True
        if 'campaign_skillsets' in unit and 'campaign_skillsets' in new_unit:
            for skillset in unit['campaign_skillsets'].keys():
                for trait in skillset:
                    traitname = trait
                    if overrides and trait in overrides.keys():
                        traitname = overrides[trait]
                    if traitname in new_unit['campaign_skillsets'][skillset].keys() and unit['campaign_traits'][skillset][traitname]:
                        new_unit['campaign_skillsets'][skillset][traitname] = True
        #Calculate List Price
        new_unit['Price'] = calculate_unit_price(new_unit)

    return new_army_list
