import discord
from discord.ext import commands
import json
import urllib
import random

class Champion:
    def __init__(self, k, n, t, p):
        self.key = k
        self.name = n
        self.tags = t
        self.partype = p

class Item:
    def __init__(self, k, n, t, m):
        self.key = k
        self.name = n
        self.tags = t
        self.maps = m

def saveToFile(path):
    url = urllib.request.urlopen(path)
    strona = str(url.read())
    pathList = path.split("/")
    file = open("files/" + pathList[len(pathList) - 1], "w")
    file.write(strona.strip("b\'"))
    file.close()

def champNameChecker(c):
    ck, cn = c, c
    nameList = c.split(' ')
    if len(nameList) > 1:
        for part in nameList:
            part = part.capitalize()
        c = " ".join(nameList)
    nameList = c.split('\'')
    if len(nameList) > 1:
        for part in nameList:
            part = part.capitalize()
        c = "".join(nameList)
    for key in champdata["data"]:
        keyList = champdata["data"][key]["name"].split('\'')
        compareName = "".join(keyList).lower().capitalize()
        if c == compareName:
            ck = key
            cn = champdata["data"][key]["name"]
            break
    return ck, cn
    
def loadItems():
    mythicList, bootList, legendaryList = [], [], []
    for el in itemdata["data"]:
        name = itemdata["data"][el]["name"]
        try: 
            depth = itemdata["data"][el]["depth"]
        except:
            depth = 0
        if depth == 3 and itemdata["data"][el]["description"].count("<rarityMythic>") > 0: 
            mythicList.append(Item(el, itemdata["data"][el]["name"], itemdata["data"][el]["tags"], itemdata["data"][el]["maps"]))
        elif depth == 3 and itemdata["data"][el]["description"].count("<rarityMythic>") == 0 or name == "Infinity Edge" or name == "Rabadon's Deathcap" or name == "Mejai's Soulstealer":
            legendaryList.append(Item(el, itemdata["data"][el]["name"], itemdata["data"][el]["tags"], itemdata["data"][el]["maps"]))
        elif depth == 2 and itemdata["data"][el]["tags"].count("Boots") == 1:
            bootList.append(Item(el, itemdata["data"][el]["name"], itemdata["data"][el]["tags"], itemdata["data"][el]["maps"]))
    return mythicList, bootList, legendaryList

def itemRecommendation(champion, map):
    mythicItems, boots, legendaryItems = mythicItemsList, bootsList, legendaryItemsList
    for el in mythicItemsList:
        if el.maps[map] == False:
            mythicItems.remove(el)
            print(el.name)
        elif champion.partype != "Mana" and (el.tags.count("Mana") > 0 or el.tags.count("ManaRegen") > 0):
            mythicItems.remove(el)
    for el in legendaryItemsList:
        if el.maps[map] == False:
            legendaryItems.remove(el)
            print(el.name)
        elif champion.partype != "Mana" and (el.tags.count("Mana") > 0 or el.tags.count("ManaRegen") > 0):
            legendaryItems.remove(el)
    for el in bootsList:
        if el.maps[map] == False:
            boots.remove(el)
    itemsToBuild = [mythicItems[random.randint(0, len(mythicItems) - 1)].name, boots[random.randint(0, len(boots) - 1)].name]
    i = 4
    while i > 0:
        draw = legendaryItems[random.randint(0, len(legendaryItems) - 1)].name
        if itemsToBuild.count(draw) == 0:
            itemsToBuild.append(draw)
        else:
            i += 1
        i -= 1
    return itemsToBuild

saveToFile("https://ddragon.leagueoflegends.com/api/versions.json")
verdata = json.loads(open('files/versions.json').read().replace('\\', ''))
saveToFile("https://ddragon.leagueoflegends.com/cdn/" + verdata[0] + "/data/en_US/champion.json")
saveToFile("https://ddragon.leagueoflegends.com/cdn/" + verdata[0] + "/data/en_US/item.json")
saveToFile("https://ddragon.leagueoflegends.com/cdn/" + verdata[0] + "/data/en_US/runesReforged.json")
saveToFile("https://ddragon.leagueoflegends.com/cdn/" + verdata[0] + "/data/en_US/summoner.json")
champdata = json.loads(open('files/champion.json').read().replace('\\', '').replace('"curing"', "curing"))
itemdata = json.loads(open('files/item.json').read().replace('\\', '').replace('"She swore to dedicate her life to his destruction. The gauntlets heard."', 'She swore to dedicate her life to his destruction. The gauntlets heard.'))
runedata = json.loads(open('files/runesReforged.json').read().replace('\\', ''))
spelldata = json.loads(open('files/summoner.json').read().replace('\\', '').replace('"color', 'color').replace('">', '>'))
mythicItemsList, bootsList, legendaryItemsList = loadItems()
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix = '-',  intents = intents)

@bot.command()
async def ultimatebravery(ctx, champion, map):
    if map == "draft":
        mapCode = "11"
    elif map == "aram":
        mapCode = "12"
    elif map == "blitz":
        mapCode = "21"
    champOriginal = champion.capitalize()
    champKey, champName = champNameChecker(champOriginal)
    champTags = champdata["data"][champKey]["tags"]
    champPartype = champdata["data"][champKey]["partype"]
    c = Champion(champKey, champName, champTags, champPartype)
    itemsToBuildList = itemRecommendation(c, mapCode)
    await ctx.send((", ".join(itemsToBuildList)))

bot.run('token')