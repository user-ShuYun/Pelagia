extends RefCounted
## Playable locations, photography objectives and local save journal.
const SITES=[
	["A","琉光浅礁","SUNLIT GARDEN",Vector3(0.,-5.5,8.),-2.4,0.,"沿白沙小径潜入珊瑚丛。蓝倒吊成群经过，头顶偶尔有蝠鲼掠过。"],
	["B","白沙湾","SILVER LAGOON",Vector3(-66.,-4.66,-26.5),-14.,0.,"先贴近沙地，再放慢速度。花园鳗群会从洞中探出身子。"],
	["C","海扇峡谷","GORGONIAN GATE",Vector3(66.,-12.9,1.9),3.4,-2.,"古老的拱门横跨礁壁，向光的坡面上生长着大片海扇。"],
	["D","远星号残骸","THE FAR STAR",Vector3(-39.5,-11.96,82.5),-17.,37.,"一艘科考船停在海沟边缘。沿着倾斜的甲板寻找鱼群。"],
	["E","铜叶海林","KELP CATHEDRAL",Vector3(-121.1,-8.86,40.),4.,-6.,"沿着海带林间的光隙游动，寻找在褐色叶片间穿梭的身影。"],
	["F","远洋蓝脊","PELAGIC RIDGE",Vector3(-18.,-10.7,-102.),4.,-6.,"这里的海床陡然下沉。留在蓝水中，等候体形庞大的过客。"],
	["G","群鲨航道","SHARK PASS",Vector3(103.,-8.4,-76.),-1.,0.,"水流汇合的山脊间，双髻鲨沿暗流盘旋。抬高镜头寻找它们的剪影。"],
	["I","暮光断层","TWILIGHT SHELF",Vector3(110.,-41.5,69.),0.,0.,"自然光在此渐渐消散。切换探灯，寻找光点之间的细长身躯。"],
	["H","静渊热泉","ABYSSAL VENTS",Vector3(112.,-138.6,122.65),-7.,4.,"沉入黑暗深处，循着热泉喷出的细流寻找发光生物。"],
	["J","鲸歌深蓝","WHALE SOUND",Vector3(-390.,-12.43,-363.),7.,3.,"向北远望，座头鲸母子会顺着深水流游过。蓝鲸在更远的地方换气。"],
	["K","银潮风暴","THE SILVER CURRENT",Vector3(26.,-10.61,-479.),8.,0.,"海豚在洋流前方结队。靠近鱼群边缘，等银色的鱼阵在镜头前翻转。"],
	["L","漂光水母海","GARDEN OF BELLS",Vector3(523.,-32.,172.),3.,-4.,"陡峭的海底盆地收留了许多水母。关掉探灯，在暗水中观察它们的光。"],
	["M","海龟草甸","TURTLE MEADOW",Vector3(-482.,-3.51,185.6),-7.,1.,"温暖的浅水草甸是海龟休息的地方。留意扁平的甲壳和宽大的前肢。"],
	["N","石灰岩回廊","LIMESTONE VAULTS",Vector3(-506.,-13.64,-97.81),1.,0.,"岩拱沿着山脊接连出现。贴近海床向前游，光会从顶部的间隙照进来。"],
	["O","鲸落盆地","WHALEFALL",Vector3(233.,-184.2,502.),-13.,0.,"一副鲸骨在海底形成了一小片栖息地。沿着脊椎寻找来访的深海鱼。"],
	["P","寒流边缘","NORTHERN PASSAGE",Vector3(442.,-10.44,-383.),6.,1.,"这里能远远看见黑白相间的虎鲸。观察它们穿过鲱鱼群时的阵形。"],
	["Q","锦鳞浅台","THE NURSERY",Vector3(436.,-4.46,-80.),-4.,2.,"小鱼借珊瑚的缝隙藏身。慢慢游近岩头，用长焦观察鱼身的斑纹。"],
	["R","潮汐观测站","TIDAL OBSERVATORY",Vector3(-243.,-15.14,490.),-7.,0.,"海底观测站坐落在南侧沙台。沿着观测窗和支架寻找成群的鲷科鱼。"]
]
const MISSIONS=[
	["初见珊瑚海","在浅礁留下三条鱼的侧影。",["nanyouhagi","kiirohagi","kakurekumanomi"]],
	["白沙里的花园","用长焦记录两种花园鳗和一匹海马。",["chinanago","nishikianago","tatsunootoshigo"]],
	["穿过拱门","拍下穿梭于海扇和裂缝之间的居民。",["napoleon","utsubo","minokasago"]],
	["沉船来客","沿甲板和船尾搜寻三位常客。",["madai","matoudai","houbou"]],
	["林间潜影","在褐藻中分辨不同的轮廓。",["kobudai","ainame","shirozake"]],
	["与巨兽同行","在开阔蓝水中拍下三种截然不同的泳姿。",["rhincodon_typus","mobula_birostris","mola_mola"]],
	["捕食者航道","留意不同鲨鱼的背鳍与头部。",["sphyrna_mokarran","galeocerdo_cuvier","carcharodon_carcharias"]],
	["无光之海","在暮光断层与热泉区寻找奇异的光点。",["regalecus_glesne","macropinna_microstoma","himantolophus_groenlandicus"]],
	["鱼群之心","拍下三种会在水中汇成银色长河的小鱼。",["katakuchi","maiwashi","urumeiwashi"]],
	["鲸歌深蓝","在外海等待体形相差悬殊的三位旅伴。",["megaptera_novaeangliae","balaenoptera_musculus","stenella_attenuata"]],
	["银潮掠影","在鱼阵四周寻找两种海豚和一位长吻猎手。",["delphinus_delphis","tursiops_truncatus","istiophorus_platypterus"]],
	["漂浮花园","靠近三种水母，观察伞盖的颜色和脉动。",["aurelia_aurita","chrysaora_fuscescens","aequorea_victoria"]],
	["草甸里的旅客","在海草上方用侧面和俯视镜头记录海龟。",["chelonia_mydas","eretmochelys_imbricata","caretta_caretta"]],
	["回廊伏击者","循着石灰岩的阴影寻找藏身在此的猎手。",["sphyraena_barracuda","heterodontus_portusjacksoni","cephalopholis_argus"]],
	["最后的盛宴","沿着鲸骨上方的水柱，寻找深海的访客。",["coryphaenoides_armatus","stygiomedusa_gigantea","tiburonia_granrojo"]],
	["寒流交汇","在寒流中追踪黑白轮廓和银色鱼阵。",["orcinus_orca","lagenorhynchus_obliquidens","nishin"]],
	["锦鳞的颜色","在浅台收集铜色、火红和浅蓝色的鱼影。",["chelmon_rostratus","centropyge_loriculus","acanthurus_leucosternon"]],
	["观测窗之外","围着科考站巡游，记录窗外三种常客。",["sparus_aurata","suzuki","sphaeramia_orbicularis"]],
	["条纹与眼斑","对比三种蝶鱼面颊和尾柄附近的斑纹。",["chaetodon_lunula","chaetodon_capistratus","chaetodon_ornatissimus"]],
	["珊瑚里的白带","辨认小丑鱼身上白色条带的形状与数目。",["amphiprion_frenatus","amphiprion_polymnus","amphiprion_clarkii"]],
	["深蓝面具","观察眼睛周围的蓝环、细线与金色鳞边。",["pomacanthus_xanthometopon","pomacanthus_navarchus","pomacanthus_paru"]],
	["透明的骨架","让光线穿过天竺鲷的长鳍和尾鳍。",["pterapogon_kauderni","sphaeramia_nematoptera","apogon_maculatus"]],
	["无声飞行","在沙地、礁壁和蓝水里分别找一对宽翼。",["taeniura_lymma","mobula_alfredi","aetobatus_narinari"]],
	["暮光来信","进入暗水，辨认三种闪着冷光的生物。",["argyropelecus_aculeatus","myctophum_punctatum","malacosteus_niger"]],
	["悬在海中的帆","比较高耸的背鳍、长长的白丝和镰形尾鳍。",["zebrasoma_velifer","heniochus_acuminatus","variola_louti"]],
	["鹦嘴鱼的餐桌","寻找三种有着厚唇和喙状牙板的礁鱼。",["scarus_ghobban","bolbometopon_muricatum","scarus_niger"]],
	["从浅礁到远洋","追随黄尾、金斑与皮革般的深色背甲。",["chrysiptera_parasema","siganus_guttatus","dermochelys_coriacea"]],
	["藏着开关的背鳍","侧面拍下三种鳞鲀的第一根背棘。",["balistapus_undulatus","balistoides_viridescens","rhinecanthus_aculeatus"]],
	["地图与星空","记录河鲀身上的曲线、星点和鞍形斑。",["arothron_mappa","arothron_stellatus","canthigaster_valentini"]],
	["会游泳的盒子","看看它们的硬甲和长角，试着拍下侧面轮廓。",["ostracion_meleagris","lactoria_cornuta","lactophrys_triqueter"]],
	["白沙上的足迹","贴近沙地，在三种鱼的下颌寻找细长的须。",["mulloidichthys_flavolineatus","parupeneus_barberinus","parupeneus_bifasciatus"]],
	["沿着蓝线","留意蓝线的走向，以及其中一条鱼身上的黑点。",["lutjanus_quinquelineatus","lutjanus_bengalensis","lutjanus_rivulatus"]],
	["石隙里的眼睛","在暗处找到三对硕大的眼睛。",["myripristis_berndti","sargocentron_spiniferum","neoniphon_sammara"]],
	["一闪而过","从鱼群的侧后方捕捉蓝鳍、黄斑和金色条带。",["caranx_melampygus","carangoides_fulvoguttatus","gnathanodon_speciosus"]],
	["镰刀与飘带","等待背鳍和臀鳍上的细丝舒展开来。",["alectis_ciliaris","alectis_indica","trachinotus_falcatus"]],
	["幼鱼的衣裳","记录橙色鳍缘、黑色眼带和巧克力般的褐色。",["platax_pinnatus","platax_orbicularis","plectorhinchus_chaetodonoides"]],
	["微距来客","试用长焦找到三条比手指还细的小鱼。",["gobiodon_okinawae","gobiodon_histrio","elacatinus_oceanops"]],
	["旗帜迎流","等待虾虎鱼和火箭鱼把前背鳍张开。",["stonogobiops_yasha","nemateleotris_decora","nemateleotris_helfrichi"]],
	["沙上的彩带","金黄、橙点和蓝色侧线分别属于谁？",["cryptocentrus_cinctus","valenciennea_puellaris","valenciennea_strigata"]],
	["夜色中的花纹","切换到月夜，尝试用探灯辨认三种细密条纹。",["plectorhinchus_lineatus","plectorhinchus_vittatus","haemulon_sciurus"]],
	["岩石的伪装","在阴影下寻找八条腕和一对眼睛。",["enteroctopus_dofleini","octopus_vulgaris","amphioctopus_marginatus"]],
	["腕间的图案","比较亮蓝圆环、白色宽带和褐色斑块。",["hapalochlaena_lunulata","wunderpus_photogenicus","thaumoctopus_mimicus"]],
	["在深处漂浮","去暗水里找一对耳状鳍、一条长触腕和一件披风。",["grimpoteuthis","magnapinna","vampyroteuthis_infernalis"]],
	["巨眼与微光","让巨型鱿鱼和萤火鱿都在你的取景框里留下记录。",["architeuthis_dux","dosidicus_gigas","watasenia_scintillans"]],
	["波动的裙边","绕着乌贼游一圈，观察体侧的鳍如何起伏。",["sepia_officinalis","sepia_apama","metasepia_pfefferi"]]
]
var filed={}
var pages=[]
var visited={}
var clocks=0.
var mission=0
var target=""
var route=""
var last:Dictionary={}
var prefs={"quality":1,"sensitivity":.0021,"music":.44,"effects":.71,"drift":true,"invert":false,"exposure":1.,"fov":65.,"tips":true,"full":false,"fps":false}
var root_path="user://"
var profile_exists=false
var session_id=""
var latest=""
var achievements=[]
var bestshots={}
var started=false

func open(test:bool):
	session_id=Time.get_datetime_string_from_system().replace(":","").replace("-","").replace("T","-")
	if test:
		root_path="user://validation/"+session_id+"-"+str(Time.get_ticks_msec())+"/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(root_path+"Photos"))
	if FileAccess.file_exists(root_path+"dive.json") or FileAccess.file_exists(root_path+"dive.prev"):
		restore()

func restore():
	for filename in ["dive.json","dive.prev"]:
		var src=root_path+filename
		if not FileAccess.file_exists(src):continue
		var reader=JSON.new()
		if reader.parse(FileAccess.get_file_as_string(src))!=OK:continue
		var data=reader.data
		if not data is Dictionary:continue
		if typeof(data.get("filed"))!=TYPE_DICTIONARY:continue
		filed=data.filed
		pages=data.get("pages",[])
		visited=data.get("visited",{})
		clocks=data.get("clocks",0.)
		mission=clampi(int(data.get("mission",0)),0,MISSIONS.size()-1)
		target=data.get("target","")
		route=data.get("route","")
		last=data.get("last",{})
		prefs.merge(data.get("prefs",{}),true)
		prefs.quality=clampi(int(prefs.quality),0,2)
		started=not last.is_empty()
		profile_exists=started
		return

func save():
	var folder=DirAccess.open(root_path)
	var data={"version":2,"filed":filed,"pages":pages,"visited":visited,"clocks":clocks,"mission":mission,"target":target,"route":route,"prefs":prefs,"last":last}
	var f=FileAccess.open(root_path+"dive.tmp",FileAccess.WRITE)
	if not f:return false
	f.store_string(JSON.stringify(data))
	f.flush()
	var ok=f.get_error()==OK
	f.close()
	if not ok:return false
	if folder.file_exists("dive.json"):
		if folder.file_exists("dive.prev"):folder.remove("dive.prev")
		if folder.rename("dive.json","dive.prev")!=OK:return false
	if folder.rename("dive.tmp","dive.json")!=OK:return false
	profile_exists=not last.is_empty()
	return true

func location(code):
	for a in SITES:
		if a[0]==code:return a
	return SITES[0]
func closest(p):
	var best=0
	var dist=1e8
	for i in SITES.size():
		var z=SITES[i][3]
		var d=p.distance_squared_to(z)
		if d<dist:best=i;dist=d
	return best

func count_mission(i:int):
	var n=0
	for k in MISSIONS[i][2]:
		if filed.has(k):n+=1
	return n
func complete(i:int):return count_mission(i)==MISSIONS[i][2].size()
func done():
	var n=0
	for i in MISSIONS.size():
		if complete(i):n+=1
	return n
func next_subject():
	for i in MISSIONS[mission][2]:
		if not filed.has(i):return i
	return ""

func record(image:Image,aim:Dictionary,site:String,light:int,depth:float,angle:float,key_name:String):
	var key=aim.get("key","")
	var uid=Time.get_datetime_string_from_system().replace(":","").replace("-","").replace("T","-")
	var path="Photos/"+uid+"_"+("%05d"%(pages.size()+1))+"_"+(key if key else "seascape")+".png"
	if image.save_png(root_path+path)!=OK:return {}
	var stars=0
	var is_new=false
	var before=done()
	if key:
		var distance=maxf(.1,aim.at)
		var scale=aim.length/distance/tan(deg_to_rad(angle*.5))
		stars=1
		if scale>.095 and scale<2.32:stars+=1
		if aim.quality<.043 and scale>.22 and scale<1.78:stars+=1
		is_new=not filed.has(key)
	var page={"key":key,"name":key_name,"site":site,"light":light,"depth":snappedf(depth,.1),"path":path,"stars":stars,"date":Time.get_date_string_from_system()}
	latest=path
	pages.append(page)
	if key:
		if is_new or int(filed[key].stars)<=stars:filed[key]=page
		if target==key:target=""
		if complete(mission):
			for n in MISSIONS.size():
				var j=(mission+n+1)%MISSIONS.size()
				if not complete(j):mission=j;break
	save()
	return {"stars":stars,"is_new":is_new,"completed":done()>before,"path":root_path+path}

