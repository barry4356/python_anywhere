from ArmyBookUtils.Utils import book_name_to_json_name
from ArmyListUtils.Utils import calculate_unit_price, add_unit_to_list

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
        if 'unit_type' not in unit.keys():
            continue
        unittype = unit["unit_type"]
        if overrides and unittype in overrides.keys():
            unittype = overrides[unit["unit_type"]]
        if unittype not in armyBook["Units"].keys():
            continue
        #Add empty units to our new army list (no campaign XP, no upgrades)
        add_unit_to_list(new_army_list, armyBook, unittype, unitname=unit["name"], unit_uuid=uuid)
        new_unit = new_army_list["Units"][uuid]
        if 'combined' in unit.keys() and 'combined' in new_unit.keys():
            if unit['combined'] and new_unit.get('models', 1) > 1:
                new_unit['combined'] = True
            else:
                new_unit['combined'] = False
        if 'embedded_in' in unit.keys():
            new_unit['embedded_in'] = unit['embedded_in']
        if 'embedded_by' in unit.keys():
            new_unit['embedded_by'] = unit['embedded_by']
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
        new_unit['campaign_xp'] = unit.get('campaign_xp',0)
        if 'campaign_traits' in unit and 'campaign_traits' in new_unit:
            for trait in unit['campaign_traits']:
                newtrait = trait
                if overrides and trait in overrides.keys():
                    newtrait = overrides[trait]
                if newtrait in new_unit['campaign_traits'] and unit['campaign_traits'][trait]:
                    new_unit['campaign_traits'][newtrait] = True
        if 'campaign_injuries' in unit and 'campaign_injuries' in new_unit:
            for injury in unit['campaign_injuries']:
                newinjury = injury
                if overrides and injury in overrides.keys():
                    newinjury = overrides[injury]
                if newinjury in new_unit['campaign_injuries'] and unit['campaign_injuries'][injury]:
                    new_unit['campaign_injuries'][newinjury] = True
        if 'campaign_talents' in unit and 'campaign_talents' in new_unit:
            for talent in unit['campaign_talents']:
                newtalent = talent
                if overrides and talent in overrides.keys():
                    newtalent = overrides[talent]
                if newtalent in new_unit['campaign_talents'] and unit['campaign_talents'][talent]:
                    new_unit['campaign_talents'][newtalent] = True
        if 'campaign_skillsets' in unit and 'campaign_skillsets' in new_unit:
            for skillset in unit['campaign_skillsets'].keys():
                newskillset = skillset
                if overrides and skillset in overrides.keys():
                    newskillset = overrides[skillset]
                for skill in unit['campaign_skillsets'][skillset].keys():
                    newskill = skill
                    if overrides and skill in overrides.keys():
                        newskill = overrides[skill]
                    if newskill in new_unit['campaign_skillsets'][newskillset].keys() and unit['campaign_skillsets'][skillset][skill]:
                        new_unit['campaign_skillsets'][newskillset][newskill] = True
    #Reset and recalculate list price after upgrading
    new_army_list['Price'] = 0
    new_army_list['campaign_filter'] = armyList.get('campaign_filter', False)
    for uuid in new_army_list["Units"].keys():
        new_unit = new_army_list["Units"][uuid]
        #Calculate List Price
        new_unit['price'] = calculate_unit_price(new_unit)
        new_army_list['Price'] += new_unit['price']
        #Remove embedded links if one of the units didn't make the new list
        if 'embedded_in' in new_unit.keys():
            if new_unit['embedded_in'] not in new_army_list['Units']:
                del new_unit['embedded_in']
        if 'embedded_by' in new_unit.keys():
                    if new_unit['embedded_by'] not in new_army_list['Units']:
                        del new_unit['embedded_by']

    return new_army_list
