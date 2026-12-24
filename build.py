"""Builds index.html from the trip data below. Run: python3 build.py"""
import html
import re
from datetime import datetime, timezone
from urllib.parse import quote
from pathlib import Path

def a(t, u): return f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{t}</a>'
def gmap(q, t='地图'): return a(t, 'https://www.google.com/maps/search/?api=1&query=' + quote(q))
def gf(x, y, d, t='查票价'): return a(t, f'https://www.google.com/travel/flights?q=one%20way%20flights%20from%20{x}%20to%20{y}%20on%20{d}&curr=GBP&hl=zh-CN')
def bk(p, i, o, t='去订'): return a(t, f'https://www.booking.com/{p}{"&" if "?" in p else "?"}checkin={i}&checkout={o}&group_adults=2&no_rooms=1&selected_currency=GBP')

UPDATED = '12 月 23 日'
CITY = {'cn': '路上', 'hk': '香港', 'se': '首尔', 'la': '洛杉矶', 'sf': '旧金山', 'lv': '拉斯维加斯'}
OK, NO, ASK = ('ok', '机票已订'), ('no', '机票还没订'), ('ask', '还没定')

# Clock names and winter UTC offsets. No place on this trip changes its clock between 23 Dec and 13 Jan.
ZONE = {'gb': ('伯明翰', 0), 'ist': ('伊斯坦布尔', 3), 'cn': ('北京', 8), 'hk': ('香港', 8), 'se': ('首尔', 9), 'la': ('洛杉矶', -8), 'sf': ('旧金山', -8), 'lv': ('拉斯维加斯', -8)}
# Clock of each row where it is not simply the day's city
CLOCK = {'2026-12-23': ['gb', 'ist'], '2026-12-24': ['ist', 'ist'], '2026-12-28': ['cn', 'cn'], '2026-12-30': ['hk', 'se', 'se', 'se'], '2026-12-31': ['se', 'se'] + ['la'] * 7, '2027-01-05': ['sf', 'sf', 'lv']}
# When a row without an exact time stops being "next" (never shown on the page)
UNTIL = {'早上': 10, '中午前': 12, '上午': 12, '白天': 18, '下午': 18, '傍晚': 19, '晚上': 24, '落地后': 24}
CHOICE = ('不想去', '想早起')   # alternatives, never "next"

# date, weekday, city key, short label, title, tag, [(time, title, text, links)]
DAYS = [
('2026-12-23', '三', 'cn', '出发', '他：伯明翰 → 伊斯坦布尔', OK, [
  ('13:35', '伯明翰起飞', 'Pegasus 航空，落在亚洲那边的萨比哈·格克琴机场（SAW）。', []),
  ('晚上', '住塔克西姆一带', '明天从另一个机场走，今晚在市区住一夜。她在上海上班。', [gmap('Taksim Square Istanbul')]),
]),
('2026-12-24', '四', 'cn', '路上', '他：伊斯坦布尔 → 北京大兴', OK, [
  ('中午前', '从塔克西姆去机场', '坐机场大巴到伊斯坦布尔机场（IST），约 90 分钟。', [gmap('Istanbul Airport IST')]),
  ('15:50', '伊斯坦布尔起飞', '南航 CZ680，第二天 05:45 到大兴。', []),
]),
('2026-12-25', '五', 'cn', '成都', '两人到成都会合', None, [
  ('05:45', '他到北京大兴', '再飞成都双流，机票已订。', []),
  ('晚上', '她从上海飞成都', '下班后出发。', []),
]),
('2026-12-26', '六', 'cn', '西昌', '成都 → 西昌', None, [('白天', '坐动车去西昌', '约 3 小时。', [])]),
('2026-12-27', '日', 'cn', '西昌', '西昌玩一天', None, [('晚上', '收拾行李', '明天开始连着赶路，羽绒服放随身行李。', [])]),
('2026-12-28', '一', 'hk', '香港', '西昌 → 广州 → 香港', OK, [
  ('白天', '飞广州白云', '机票已订。', []),
  ('落地后', '高铁去香港西九龙', '从广州南站上车。', [gmap('Hong Kong West Kowloon Station')]),
]),
('2026-12-29', '二', 'hk', '香港', '香港', None, [
  ('上午', '湾仔办事', '', [gmap('Wan Chai Hong Kong')]),
  ('下午', '自由活动', '', []),
]),
('2026-12-30', '三', 'se', '首尔', '香港 → 首尔', OK, [
  ('13:40', '香港起飞', 'Air Premia YP802，18:20 到仁川。起飞时间以票面为准。', []),
  ('20:30 前后', '到首尔站，放行李', '酒店还没订。', [gmap('Seoul Station')]),
  ('到 22:00', '光化门市集', '', [gmap('Gwanghwamun Square Seoul')]),
  ('到 23:00', '清溪川灯会', '冬天零下，穿厚一点。', [gmap('Cheonggyecheon Plaza Seoul')]),
]),
('2026-12-31', '四', 'la', '跨年', '首尔 → 洛杉矶，跨年', OK, [
  ('10:00 前', '离开首尔市区', '值机柜台起飞前 1 小时关闭。', [gmap('Incheon Airport Terminal 1')]),
  ('13:20', '仁川起飞', 'YP101。', []),
  ('07:20', '到洛杉矶', '还是 12 月 31 日早上。', [gmap('Los Angeles International Airport')]),
  ('10:00', '酒店寄存行李', '吃早午饭。', [gmap('Dunes Inn Sunset 5625 Sunset Blvd Los Angeles')]),
  ('13:00', '格里菲斯天文台', '看好莱坞标志。这天只开 12:00–17:00。', [gmap('Griffith Observatory')]),
  ('15:00', '入住，睡到 18:45', '', []),
  ('19:30', '跨年晚饭：Kali', '米其林一星牛排馆，在好莱坞。还没订好，进度见「要订的」。', [gmap('Kali Restaurant 5722 Melrose Ave Los Angeles')]),
  ('22:00', '去 Grand Park', '平时打车约 27 分钟，公交加地铁约 40 分钟。回酒店坐地铁 B 线，这天免费，通宵有车。', [gmap('Gloria Molina Grand Park Los Angeles')]),
  ('23:55', '市政厅灯光投影，零点倒数', '免费，20:00–01:00。', []),
]),
('2027-01-01', '五', 'la', '元旦', '洛杉矶：环球影城，或换别的', ASK, [
  ('10:00', '环球影城', '开 09:00–20:00，先玩任天堂世界。坐地铁 B 线到 Universal City 站。门票约 155 美元一人。', [gmap('Universal Studios Hollywood')]),
  ('不想去', '换成睡懒觉加海边', '圣莫尼卡和威尼斯海滩放今天，明天就只去盖蒂中心，轻松很多。盖蒂今天关门。', [gmap('Santa Monica Pier')]),
  ('想早起', '玫瑰花车游行', '08:00 开始，路边免费看，坐地铁 A 线去帕萨迪纳。', [gmap('Rose Parade Colorado Blvd Pasadena')]),
]),
('2027-01-02', '六', 'la', '海边', '洛杉矶：盖蒂中心 + 海边', None, [
  ('上午', '盖蒂中心', '', [gmap('Getty Center Los Angeles')]),
  ('下午', '威尼斯海滩', '', [gmap('Venice Beach Boardwalk')]),
  ('傍晚', '圣莫尼卡看日落', '', [gmap('Santa Monica Pier')]),
]),
('2027-01-03', '日', 'sf', '旧金山', '洛杉矶 → 旧金山', NO, [
  ('10:50', '参考航班：Alaska', '12:22 到。', [gf('LAX', 'SFO', '2027-01-03')]),
  ('下午', '缆车、北滩、渔人码头', '', [gmap('Fishermans Wharf San Francisco')]),
]),
('2027-01-04', '一', 'sf', '伯克利', '旧金山：伯克利 + 金门大桥', None, [
  ('09:30', '伯克利免费导览', '要提前约。', [a('预约', 'https://visit.berkeley.edu/campus-tours/free-guided-walking-tours')]),
  ('下午', '金门大桥', '', [gmap('Golden Gate Bridge Welcome Center')]),
]),
('2027-01-05', '二', 'lv', '飞赌城', '旧金山 → 拉斯维加斯', NO, [
  ('白天', '恶魔岛、渡轮大厦', '恶魔岛要提前买票。', [a('订恶魔岛', 'https://alcatrazcitycruises.com/'), gmap('San Francisco Ferry Building')]),
  ('21:26', '参考航班：Frontier', '奥克兰机场起飞，22:58 到。', [gf('OAK', 'LAS', '2027-01-05')]),
  ('24:00 前', '在机场领胸卡', '两人各带护照和注册二维码。晚点了就明早再领。', []),
]),
('2027-01-06', '三', 'lv', 'CES ①', 'CES 第一天：智能家居', None, [
  ('10:00', '开馆，先领 Sphere 的票', '威尼斯人展馆 1 层，10:30–12:00 发票。凭胸卡一人一张，不能代领。', [gmap('The Venetian Expo')]),
  ('11:00', '2 层智能家居', 'Aqara、Ecovacs、SwitchBot、Govee 都在这层，展位号见「CES」。', []),
  ('14:00', '万 AIChef 厨电发布', '现场做菜试吃，要先报名。没批就继续逛。', [a('报名', 'https://luma.com/evnq1ew1')]),
  ('15:30', '走天桥去 Sphere', '先看展示，16:45 入座，17:00 联想主题演讲。17:30 以后不让进。', [gmap('Sphere Las Vegas'), a('官方说明', 'https://www.ces.tech/lenovo')]),
  ('18:30', '吃晚饭', 'Home Assistant 那场只有小食，先吃饱。', []),
  ('20:00', 'Home Assistant 团队见面会', '就在威尼斯人里面的 Rockhouse。带护照。', [a('报名', 'https://luma.com/bm6twcfq'), gmap('Rockhouse Las Vegas Grand Canal Shoppes')]),
]),
('2027-01-07', '四', 'lv', 'CES ②', 'CES 第二天：大品牌和 AI', None, [
  ('09:00', '会展中心中馆', '人最少的时候先看 LG、TCL、海信、石头。', [gmap('Las Vegas Convention Center Central Hall')]),
  ('13:00', '北馆：企业 AI', '在馆里吃午饭，再慢慢看。', []),
  ('16:00', '坐 Tech Express 去威尼斯人', '免费班车，约 10 分钟一班，在中央广场上车。', []),
  ('17:00', 'CES 官方智能家居酒会', '威尼斯人 Casanova 504，17:00–19:00，凭胸卡进。', [a('官方页面', 'https://www.ces.tech/topics/smart-home/')]),
  ('19:00', 'GBI 出海峰会', '18:00 签到，19:00 开场。批准以后才知道地址。', [a('报名', 'https://luma.com/vxsi69qh')]),
]),
('2027-01-08', '五', 'lv', 'CES ③', 'CES 第三天：创业公司和 AI', None, [
  ('08:00', 'Physical & Digital 早餐', '智能硬件圈子，到 10:00。没批就睡晚一点。', [a('报名', 'https://luma.com/ci9v7d63')]),
  ('10:30', 'Eureka Park 创业公司', '威尼斯人展馆 1 层 G 厅，最容易看到新奇东西。', [gmap('The Venetian Expo')]),
  ('14:30', 'CES Foundry：AI 专区', '在 Fontainebleau 酒店，今天是最后一天，18:00 关。', [gmap('Fontainebleau Las Vegas')]),
  ('19:15', '无界出海：创始人之夜', '中英双语，到 21:45。批准以后才知道地址。', [a('报名', 'https://luma.com/090sm79h')]),
]),
('2027-01-09', '六', 'lv', 'CES ④', 'CES 最后一天：补漏和看秀', None, [
  ('09:00', '会展中心西馆：汽车', '自动驾驶和电动车，适合拍照。', [gmap('Las Vegas Convention Center West Hall')]),
  ('11:00', '回访最想再聊的两三家', '今天 16:00 闭馆，有的展位会提前收，重要的中午前看完。', []),
  ('下午', '回酒店休息', '', []),
  ('17:00', '可选：收尾散步', 'staaake 组织的 AI 科技散步，永利的 Urth Caffé 集合，免费，约一小时。', [gmap('Urth Caffe Wynn Las Vegas')]),
  ('晚上', '看一场秀', 'Sphere《绿野仙踪》约 99–136 美元，太阳马戏《O》约 121–147 美元，场次要再查。', []),
]),
('2027-01-10', '日', 'lv', '红岩', '红岩峡谷', None, [
  ('早上', '取车，开去红岩峡谷', '08:00–17:00 开车进要提前约，约 22 美元。', [gmap('Red Rock Canyon National Conservation Area'), a('查租车', 'https://www.kayak.co.uk/cars/LAS/2027-01-10-10h/2027-01-11-18h?sort=price_a')]),
  ('晚上', '逛大道', '从酒店打车过去；累了就在楼下逛弗里蒙特街。今天去上海的航班不好，明天再走。', []),
]),
('2027-01-11', '一', 'lv', '回家', '霓虹博物馆，晚上各自回家', NO, [
  ('白天', '霓虹博物馆', '傍晚还车。', [gmap('The Neon Museum Las Vegas')]),
  ('22:20', '他：维珍直飞伦敦', '1-12 16:15 到。或 23:42 JetBlue 经纽约，便宜一些。', [gf('LAS', 'LHR', '2027-01-11')]),
  ('23:59', '她：American 经达拉斯', '1-13 16:50 到上海浦东，1-14 上班。', [gf('LAS', 'PVG', '2027-01-11')]),
]),
]

# id, title, text, price, links
TODO = [
('现在就办', '越晚越贵，或者没有它走不了', [
  ('evus', '她登记 EVUS', '没登记上不了去美国的飞机。只用官网，约 20 分钟。', '31.75 美元', [a('www.evus.gov', 'https://www.evus.gov')]),
  ('la', '洛杉矶酒店，12-31 到 1-3', 'Dunes Inn Sunset，好莱坞，8.2 分。选「12-30 前免费取消、12-28 前零付款」那间；£397 那间要预付，别选。', '£436', [bk('hotel/us/dunes-inn-sunset.zh-cn.html', '2026-12-31', '2027-01-03')]),
  ('sf', '旧金山酒店，1-3 到 1-5', 'citizenM Union Square，8.8 分。1-1 前免费取消，到店付款。', '£241', [bk('hotel/us/citizenm-san-francisco-union-square.zh-cn.html', '2027-01-03', '2027-01-05')]),
  ('se', '首尔酒店，12-30 一晚', 'Fraser Place Namdaemun，8.9 分，离首尔站约 1 公里。选大床房、12-27 前免费取消的。', '£137', [bk('hotel/kr/fraser-place-namdaemun.zh-cn.html', '2026-12-30', '2026-12-31')]),
  ('fly', '后面四段机票', '洛杉矶到旧金山、旧金山到拉斯维加斯、两人各自回家。票价不含托运：国内段大箱子一件约 45–60 美元。', '约 £1,326', [gf('LAX', 'SFO', '2027-01-03', '1-3'), gf('OAK', 'LAS', '2027-01-05', '1-5'), gf('LAS', 'LHR', '2027-01-11', '他回家'), gf('LAS', 'PVG', '2027-01-11', '她回家')]),
]),
('跨年和元旦', '跨年已定：Grand Park 倒数，免费，不用订', [
  ('kali', '跨年晚饭 Kali，12-31 19:30', '米其林一星牛排馆。要绑信用卡，提前 1 天以上取消不收钱，再晚或没去每人收 30 美元。12 月 22 日看只剩吧台区高脚桌。', '牛排 85 美元起', [a('去订', 'https://www.opentable.com/kali?dateTime=2026-12-31T19%3A30%3A00&covers=2')]),
  ('dinner', 'Kali 不合适时的备选', '都是美国菜，订了 Kali 就不用管。位子是 12 月 22 日看的，会变。', '', []),
  ('uni', '1-1 去不去环球影城', '不去就换成海边，见 1 月 1 日。', '约 155 美元一人', []),
]),
('出发前约好', '', [
  ('alc', '恶魔岛船票，1-5 白天', '', '约 48 美元一人', [a('官网', 'https://alcatrazcitycruises.com/')]),
  ('berk', '伯克利导览，1-4 09:30', '', '免费', [a('预约', 'https://visit.berkeley.edu/campus-tours/free-guided-walking-tours')]),
  ('luma', 'CES 周边活动报名', '五场，两个人各报一次，见「CES」。', '免费', []),
  ('kr', '韩国电子入境卡', '到韩国前 3 天内填，也就是 12-27 以后。', '免费', [a('e-arrivalcard.go.kr', 'https://www.e-arrivalcard.go.kr')]),
  ('car', '租车，1-10 到 1-11', '只在拉斯维加斯租；洛杉矶和旧金山坐地铁、打车。', '£62 起，不含保险', [a('比价', 'https://www.kayak.co.uk/cars/LAS/2027-01-10-10h/2027-01-11-18h?sort=price_a')]),
  ('rock', '红岩峡谷入园时段，1-10', '', '约 22 美元', []),
  ('show', '看秀的票，1-9 晚上', '', '约 99 美元起一人', []),
]),
]
BOOKED = [('拉斯维加斯酒店，1-5 到 1-11', 'Golden Nugget，老城，Carson Tower 大床房。CES 免费班车 5 号线就在 Carson Tower 门口上车，会展中心和威尼斯人都到。到店另付度假村费约 312 美元，要带护照和信用卡。1 月 2 日以前免费取消。', [gmap('Golden Nugget Las Vegas')])]
# Nights in the booked hotel, shown on each of those days
STAY = {f'2027-01-{n:02}': ('Golden Nugget', gmap('Golden Nugget Las Vegas')) for n in range(5, 11)}
# Last day each open item still matters; after that it no longer counts as "to do"
DUE = {'evus': '2026-12-31', 'la': '2026-12-31', 'sf': '2027-01-03', 'se': '2026-12-30', 'fly': '2027-01-11', 'kali': '2026-12-31', 'dinner': '2026-12-31', 'uni': '2027-01-01',
       'alc': '2027-01-05', 'berk': '2027-01-04', 'luma': '2027-01-08', 'kr': '2026-12-30', 'car': '2027-01-10', 'rock': '2027-01-10', 'show': '2027-01-09'}
DINNER = [
  ('Gable', '好莱坞，五道菜，送一杯香槟。没有星', '$175', 'Gable Hollywood Roosevelt 7000 Hollywood Blvd'),
  ('LA Prime', '市中心 35 楼看夜景，老派牛排馆。没有星', '$195', 'LA Prime Westin Bonaventure Los Angeles'),
  ('Water Grill', '市中心，美式海鲜，四道菜。没有星', '$150', 'Water Grill 544 S Grand Ave Los Angeles'),
]
EVENTS = [
  ('ev-ha', '1-6 周三 20:00', 'Home Assistant 团队见面会', '智能家居。不用审核，12-22 只剩 14 个名额，先报这个', 'https://luma.com/bm6twcfq'),
  ('ev-chef', '1-6 周三 14:00', '万 AIChef 厨电发布和试吃', '要审核', 'https://luma.com/evnq1ew1'),
  ('ev-gbi', '1-7 周四 18:00', 'GBI 出海峰会', '品牌出海，中英双语。要审核，要领英和微信号', 'https://luma.com/vxsi69qh'),
  ('ev-pd', '1-8 周五 08:00', 'Physical & Digital 早餐', '智能硬件。要审核，要领英', 'https://luma.com/ci9v7d63'),
  ('ev-bb', '1-8 周五 19:15', '无界出海：创始人之夜', '深科技出海，中英双语。要审核，要微信号', 'https://luma.com/090sm79h'),
]
BOOTHS = [
  ('威尼斯人展馆 2 层', '1 月 6 日看', [('Aqara', '51244'), ('Ecovacs 科沃斯', '51423'), ('SwitchBot', '52755'), ('Govee', '52832'), ('Reolink', '52739'), ('Withings', '53423')]),
  ('会展中心中馆', '1 月 7 日看', [('LG', '21108'), ('TCL', '25008'), ('Hisense 海信', '27300'), ('Roborock 石头', '24108'), ('Tuya 涂鸦', '23036'), ('Insta360', '20154')]),
]
COST = [('首尔 1 晚', '', 137), ('洛杉矶 3 晚', '', 436), ('洛杉矶 → 旧金山', '', 287), ('旧金山 2 晚', '', 241), ('旧金山 → 拉斯维加斯', '', 147), ('拉斯维加斯 6 晚', 'Golden Nugget，已订，含度假村费', 854), ('拉斯维加斯租车', '含保险和油（估）、红岩峡谷门票', 170), ('他回伦敦', '维珍直飞', 432), ('她回上海', '', 460), ('门票和 EVUS', '环球影城、恶魔岛各两张，EVUS 一份', 328)]
PAID = [('伯明翰 → 伊斯坦布尔', 347, 0), ('伊斯坦布尔 → 大兴', 902, 0), ('大兴 → 成都', 165, 0), ('上海 → 成都', 0, 114), ('西昌 → 广州', 106, 106), ('广州 → 香港高铁', 22, 22), ('香港 → 首尔', 158, 158), ('首尔 → 洛杉矶', 744, 744)]
sub = sum(c[2] for c in COST); him = sum(p[1] for p in PAID); her = sum(p[2] for p in PAID)
r = lambda n: f'{round(n, -2):,}'

def links(l): return f'<div class="links">{"".join(l)}</div>' if l else ''
def did(d): return 'd-' + d[5:].replace('-', '')
def md(d): return f'{int(d[5:7])} 月 {int(d[8:])} 日'
def chip(d):
    dt, wd, c, short, title, tag, _ = d
    return f'<a class="chip c-{c}" href="#{did(dt)}" data-day="{did(dt)}" data-date="{dt}"><span class="wd">周{wd}</span><b>{int(dt[5:7])}/{int(dt[8:])}</b><span class="sh">{short}</span><span class="full">{title}</span></a>'
def cut(dt, tm, off, nxt):
    """UTC time after which a row is over, as epoch seconds; None for alternatives."""
    base = datetime.fromisoformat(dt).replace(tzinfo=timezone.utc).timestamp() - off * 3600
    if tm in CHOICE: return None
    c = re.search(r'(\d\d):(\d\d)', tm)
    if c: return int(base + int(c[1]) * 3600 + int(c[2]) * 60)
    end = base + UNTIL[tm] * 3600
    return int(min(end, nxt - 3600) if nxt else end)
def diff(x, y):
    n = ZONE[x][1] - ZONE[y][1]
    return f'比{ZONE[y][0]}{"早" if n > 0 else "晚"} {abs(n)} 小时' if n else f'和{ZONE[y][0]}一样'
FLIGHT = re.compile(r'\b(?:CZ|YP)\d+\b')
def day(i, d):
    dt, wd, c, short, title, tag, items = d
    t = f'<span class="tag {tag[0]}">{tag[1]}</span>' if tag else ''
    zs = CLOCK.get(dt, [c] * len(items))
    assert len(zs) == len(items), dt
    rows, was = '', None
    for k, (tm, h, p, l) in enumerate(items):
        z = zs[k]; off = ZONE[z][1]
        if z != was:
            near = '' if z == 'cn' else f'，{diff(z, was or "cn")}'
            if was is None or ZONE[was][1] != off: rows += f'<li class="tz">{"以下" if was is None else "从这里起"}是{ZONE[z][0]}时间{near}</li>'
            was = z
        nxt = None
        if k + 1 < len(items) and re.search(r'\d\d:\d\d', items[k+1][0]): nxt = cut(dt, items[k+1][0], ZONE[zs[k+1]][1], None)
        end = cut(dt, tm, off, nxt)
        fl = FLIGHT.search(p)
        if fl: l = l + [a('航班动态', 'https://www.google.com/search?q=' + fl[0])]
        ev = next((e[0] for e in EVENTS if any(e[4] in x for x in l)), None)
        badge = (f' <span class="fl">{fl[0]}</span>' if fl else '') + (f' <span class="st" data-for="{ev}">要报名</span>' if ev else '')
        attr = f' data-end="{end}" data-off="{off}" data-zone="{ZONE[z][0]}"' if end else ''
        rows += f'<li{attr}><span class="tm">{tm}</span><div><h3>{h}{badge}</h3>{f"<p>{p}</p>" if p and not (fl and p == fl[0] + "。") else ""}{links(l)}</div></li>'
    if dt in STAY: rows += f'<li class="stay"><span class="tm">今晚住</span><div><h3>{STAY[dt][0]}</h3>{links([STAY[dt][1]])}</div></li>'
    pv = f'<a href="#{did(DAYS[i-1][0])}">‹ 前一天</a>' if i else '<span></span>'
    nx = f'<a href="#{did(DAYS[i+1][0])}">后一天 ›</a>' if i + 1 < len(DAYS) else '<span></span>'
    return f'<article class="day c-{c}" id="{did(dt)}"><header><p>{md(dt)}　周{wd}　{CITY[c]}</p><h2>{title}</h2>{t}</header><ol class="tl">{rows}</ol><nav class="pn" aria-label="前后一天">{pv}{nx}</nav></article>'
# Booked flights: the rows with a departure on days tagged OK
def booked():
    out = ''.join(f'<li><b>{n}</b><p>{p}</p>{links(l)}</li>' for n, p, l in BOOKED)
    for d in DAYS:
        for tm, h, p, l in d[6]:
            if d[5] is OK and h.endswith('起飞'):
                fl = FLIGHT.search(p)
                out += f'<li><a class="go" href="#{did(d[0])}"><span><b>{int(d[0][5:7])}/{int(d[0][8:])} {tm}　{h}</b>{f"<em class=fl>{fl[0]}</em>" if fl else ""}</span><i aria-hidden="true">›</i></a></li>'
            elif '机票已订' in p:  # booked, but no departure time or flight number in the data
                name = '他从北京大兴飞成都双流' if d[0] == '2026-12-25' else h
                out += f'<li><a class="go" href="#{did(d[0])}"><span><b>{int(d[0][5:7])}/{int(d[0][8:])}　{name}</b></span><i aria-hidden="true">›</i></a></li>'
    return out
def check(i, h, p, price='', l=(), extra=''):
    due = f' data-due="{DUE[i]}"' if i in DUE else ''
    return f'<li class="ck"><input type="checkbox" id="k-{i}" data-k="{i}"{due}><div><label for="k-{i}">{h}</label>{f"<span class=price>{price}</span>" if price else ""}{f"<p>{p}</p>" if p else ""}{extra}{links(l)}</div></li>'
dinner = '<ul class="opts">' + ''.join(f'<li><b>{n}</b><span>{p}</span><small>{w}</small>{gmap(q)}</li>' for n, w, p, q in DINNER) + '</ul>'
todo = ''.join(f'<section><h2>{g}</h2>{f"<p class=sub>{s}</p>" if s else ""}<ul class="cks">' + ''.join(check(i, h, p, pr, l, dinner if i == 'dinner' else '') for i, h, p, pr, l in it) + '</ul></section>' for g, s, it in TODO)
events = '<ul class="cks">' + ''.join(check(i, n, f'{w}<br>{p}', '', [a('去报名', u)]) for i, w, n, p, u in EVENTS) + '</ul>'
booths = ''.join(f'<div class="booth"><h3>{h}</h3><p>{w}</p><dl>' + ''.join(f'<div><dt>{n}</dt><dd>{b}</dd></div>' for n, b in l) + '</dl></div>' for h, w, l in BOOTHS)
cesdays = ''.join(f'<a class="cd" href="#{x}"><b>{d}</b><span><strong>{h}</strong>{p}</span><i aria-hidden="true">›</i></a>' for x, d, h, p in [
  ('d-0106', '1/6 三', '智能家居 + Sphere', '10:00–18:00。全天在威尼斯人一带，不用坐车'),
  ('d-0107', '1/7 四', '大品牌 + 官方智能家居酒会', '09:00–18:00。白天会展中心，傍晚回威尼斯人'),
  ('d-0108', '1/8 五', '创业公司 + AI', '09:00–18:00。Foundry 只开到今天'),
  ('d-0109', '1/9 六', '汽车、补漏、看秀', '09:00–16:00。重要的中午前看完')])

ICON = {
 'days': '<path d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4"/>',
 'ces': '<path d="M4 20V8l8-4 8 4v12M9 20v-6h6v6"/>',
 'book': '<path d="M4 12l5 5L20 6"/>',
 'cost': '<path d="M4 7h16v11H4zM4 11h16M8 15h3"/>'}
nav = ''.join(f'<a href="#{k}" data-tab="{k}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg><span>{t}</span></a>' for k, t in [('days', '每天'), ('ces', 'CES'), ('book', '要订的'), ('cost', '花费')])
here = Path(__file__).parent
page = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="color-scheme" content="light dark">
<title>CES 2027 行程</title>
<meta name="theme-color" content="#eef1f4" media="(prefers-color-scheme:light)">
<meta name="theme-color" content="#10161c" media="(prefers-color-scheme:dark)">
<meta name="apple-mobile-web-app-title" content="行程">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<style>
{(here / 'style.css').read_text(encoding='utf-8')}</style>
</head>
<body>
<script>document.documentElement.classList.add('js')</script>
<header class="top"><div class="w"><h1>CES 2027 行程</h1><p id="count">12-23 出发，1-11 回家</p></div></header>
<nav class="tabs" aria-label="页面"><div class="w">{nav}</div></nav>
<main class="w">
<section class="tab" id="days">
  <section class="up" id="up" aria-label="下一件" hidden><p class="k"><b>下一件</b><span id="left-time"></span></p><a class="go" id="up-go" href="#days"><strong id="up-tm"></strong><span id="up-h"></span></a><p class="z" id="up-z"></p><div class="links" id="up-l"></div></section>
  <a class="next" id="next" href="#book" hidden><span>还没办</span><b></b><i aria-hidden="true">›</i></a>
  <div class="daywrap"><div class="strip" id="strip" aria-label="选日期">{''.join(chip(d) for d in DAYS)}</div>
  <div class="daylist">{''.join(day(i, d) for i, d in enumerate(DAYS))}</div></div>
</section>
<section class="tab" id="ces">
  <h2 class="big">CES 怎么逛</h2>
  <p class="lead">两个人一起走。每天只逛一片，别在两个场馆之间来回跑；上午看最想看的，下午四点以后留给活动和聊天。</p>
  <div class="cds">{cesdays}</div>
  <h2>周边活动报名</h2>
  <p class="sub">都免费。每场两个人各报一次，报好打勾。要审核的只批了一个人，就两个人都不去。</p>
  {events}
  <p class="note">另有 1-7 周四 17:00 的 CES 官方智能家居酒会，凭胸卡进，在威尼斯人 Casanova 504。</p>
  <h2>智能家居展位号</h2>
  <p class="sub">展位号 12 月 22 日从官方名录查的。</p>
  <div class="booths">{booths}</div>
  <h2>到现场用得上</h2>
  <dl class="tips">
    <div><dt>胸卡</dt><dd>本人带护照和注册二维码。机场就能领：1-5 和 1-6 都是 07:00–24:00。</dd></div>
    <div><dt>包</dt><dd>每人最多两个，每个不超过 30×43×15 厘米，不能带轮子。</dd></div>
    <div><dt>Sphere 演讲票</dt><dd>1-6 当天领：威尼斯人 10:30–12:00，会展中心西馆 10:30–13:30。领完为止。</dd></div>
    <div><dt>酒店班车</dt><dd>5 号线，Golden Nugget 的 Carson Tower 门口，凭胸卡免费，约 20 分钟一班。去：7:30–10:30。回：周三到周五 16:00–18:30，周六 14:00–16:30。中午和晚上打车。</dd></div>
    <div><dt>两馆之间</dt><dd>坐免费的 Tech Express。单轨不到威尼斯人。</dd></div>
    <div><dt>打车</dt><dd>18:00 闭馆后最贵也最慢，走开十分钟再叫，或者晚点走。</dd></div>
    <div><dt>吃饭</dt><dd>馆里又贵又排队，11:30 前或 13:30 后吃。带水杯，馆里有接水的地方。</dd></div>
    <div><dt>穿</dt><dd>最舒服的鞋。白天室外十几度，馆里偏凉，加一件外套。</dd></div>
    <div><dt>聊天</dt><dd>名片多带。聊完马上拍一张展位照片，晚上才对得上人。</dd></div>
  </dl>
</section>
<section class="tab" id="book">
  <h2 class="big">要订的</h2>
  <p class="lead" id="left">订好就打勾。</p>
  {todo}
  <section><h2>已经订好的</h2><ul class="bk">{booked()}</ul></section>
  <p class="note">打勾只记在这台手机上，另一台看不到。价格是 12 月 21 日查的，两人一间，以下单页面为准。</p>
</section>
<section class="tab" id="cost">
  <h2 class="big">还要花约 £{r(sub+1000)}–{r(sub+1400)}</h2>
  <p class="lead">两人合计。机票按单程经济舱，1 美元约 £0.75。</p>
  <table><tbody>{''.join(f'<tr><td>{n}{f"<small>{s}</small>" if s else ""}</td><td>£{v:,}</td></tr>' for n, s, v in COST)}
  <tr><td>吃饭和市内交通<small>估</small></td><td>£1,000–1,400</td></tr></tbody></table>
  <h2>前半程的路费，每人</h2>
  <p class="sub">现在再买的价格，不是当时实付的钱。</p>
  <table><thead><tr><th>段</th><th>他</th><th>她</th></tr></thead><tbody>{''.join(f'<tr><td>{n}</td><td>{f"£{x}" if x else "–"}</td><td>{f"£{y}" if y else "–"}</td></tr>' for n, x, y in PAID)}
  <tr class="sum"><td>合计</td><td>£{him:,}</td><td>£{her:,}</td></tr></tbody></table>
  <p class="note">全程两人约 £{r(sub+1000+him+her)}–{r(sub+1400+him+her)}。没算伊斯坦布尔、成都、西昌、香港的住宿，成都到西昌的动车，行李费，看秀和购物。</p>
</section>
</main>
<footer class="w"><p id="net" role="status"></p>{UPDATED}更新　<a href="old.html">之前的路线比价</a></footer>
<script>
{(here / 'app.js').read_text(encoding='utf-8')}</script>
</body>
</html>
'''
# Dates in running text: 1-6 -> 1/6. Tags, scripts and styles are left alone.
parts = re.split(r'(<script.*?</script>|<style.*?</style>|<[^>]+>)', page, flags=re.S)
page = ''.join(x if x.startswith('<') else re.sub(r'(?<![\d-])(1[0-2]|[1-9])-([0-3]?\d)(?![\d-])', r'\1/\2', x) for x in parts)
(here / 'index.html').write_text(page, encoding='utf-8')
print('index.html', len(page), 'fly', 288+148+343+487, 'sub', sub)
