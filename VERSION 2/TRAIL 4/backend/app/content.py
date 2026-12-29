"""The built-in course: levels, units, and the same phrases and words in every language.

Words are in vocabulary.py. Phrases are here, and each phrase line is ``native text | romanization``. Because every language holds the same
phrases in the same order, any language can be learned from any other one. English has no
romanization. To add a phrase, add its id to a unit in _SENTENCE_UNITS and one line,
at the same position, to every language in _RAW (tests/test_content.py checks this).
"""

from .vocabulary import POLITENESS, WORD_IDS, WORD_ORDER, WORD_ORDER_ENGLISH, WORDS

LANGUAGES: dict[str, dict[str, str]] = {
    "hi-IN": {"name": "Hindi", "native": "हिन्दी", "script": "Devanagari", "glyph": "अ"},
    "te-IN": {"name": "Telugu", "native": "తెలుగు", "script": "Telugu", "glyph": "అ"},
    "ta-IN": {"name": "Tamil", "native": "தமிழ்", "script": "Tamil", "glyph": "அ"},
    "kn-IN": {"name": "Kannada", "native": "ಕನ್ನಡ", "script": "Kannada", "glyph": "ಅ"},
    "ml-IN": {"name": "Malayalam", "native": "മലയാളം", "script": "Malayalam", "glyph": "അ"},
    "bn-IN": {"name": "Bengali", "native": "বাংলা", "script": "Bengali", "glyph": "অ"},
    "mr-IN": {"name": "Marathi", "native": "मराठी", "script": "Devanagari", "glyph": "म"},
    "gu-IN": {"name": "Gujarati", "native": "ગુજરાતી", "script": "Gujarati", "glyph": "અ"},
    "pa-IN": {"name": "Punjabi", "native": "ਪੰਜਾਬੀ", "script": "Gurmukhi", "glyph": "ਅ"},
    "od-IN": {"name": "Odia", "native": "ଓଡ଼ିଆ", "script": "Odia", "glyph": "ଅ"},
    "en-IN": {"name": "English", "native": "English", "script": "Latin", "glyph": "A"},
}

# Levels hold units in teaching order: words first, then phrases that use them.
LEVELS: list[dict] = [
    {"id": "first_steps", "title": "First steps", "summary": "Greet people, introduce yourself, count and name your family.",
     "scenario": "introductions", "units": ["greetings", "introductions", "numbers", "family"]},
    {"id": "everyday", "title": "Everyday life", "summary": "Talk about food, colours and days, and order a meal.",
     "scenario": "restaurant", "units": ["food_words", "food", "colours", "days"]},
    {"id": "out_and_about", "title": "Out and about", "summary": "Find places, travel, shop and ask for help.",
     "scenario": "market", "units": ["places", "travel", "shopping", "body", "help"]},
]

_SENTENCE_UNITS: list[dict] = [
    {"id": "greetings", "title": "Greetings", "summary": "Say hello, ask how someone is and say goodbye.",
     "phrases": ["hello", "how_are_you", "i_am_fine", "thank_you", "see_you_again"]},
    {"id": "introductions", "title": "Meeting people", "summary": "Share your name and where you are from.",
     "phrases": ["my_name", "your_name", "from_hyderabad", "happy_to_meet", "speak_slowly"]},
    {"id": "food", "title": "Ordering food", "summary": "Order, ask for water and pay the bill.",
     "phrases": ["give_water", "i_am_hungry", "one_tea", "food_is_good", "bring_bill"]},
    {"id": "travel", "title": "Getting around", "summary": "Find the station and guide a driver.",
     "phrases": ["where_station", "how_far", "when_bus", "turn_left", "stop_here"]},
    {"id": "shopping", "title": "Shopping", "summary": "Ask prices and bargain politely.",
     "phrases": ["how_much", "very_expensive", "reduce_price", "want_this", "dont_want_this"]},
    {"id": "help", "title": "Asking for help", "summary": "Get help and keep a conversation going.",
     "phrases": ["help_me", "did_not_understand", "say_again", "call_doctor", "no_problem"]},
]

_WORD_UNITS: dict[str, tuple[str, str]] = {
    "numbers": ("Numbers 1 to 10", "Count to ten."),
    "family": ("Family", "Name the people closest to you."),
    "food_words": ("Food words", "Name everyday things to eat and drink."),
    "colours": ("Colours and sizes", "Describe what you see."),
    "days": ("Days of the week", "Say which day it is."),
    "places": ("Places", "Name places in a town or village."),
    "body": ("Parts of the body", "Useful at the doctor."),
}

_ALL_UNITS = {unit["id"]: {**unit, "kind": "phrases"} for unit in _SENTENCE_UNITS} | {
    unit_id: {"id": unit_id, "title": title, "summary": summary, "phrases": WORD_IDS[unit_id], "kind": "words"}
    for unit_id, (title, summary) in _WORD_UNITS.items()
}
UNITS: list[dict] = [_ALL_UNITS[unit_id] for level in LEVELS for unit_id in level["units"]]
UNIT_BY_ID: dict[str, dict] = {unit["id"]: unit for unit in UNITS}

_SENTENCE_IDS: list[str] = [phrase for unit in _SENTENCE_UNITS for phrase in unit["phrases"]]
PHRASE_IDS: list[str] = [phrase for unit in UNITS for phrase in unit["phrases"]]
UNIT_OF: dict[str, str] = {phrase: unit["id"] for unit in UNITS for phrase in unit["phrases"]}

_RAW: dict[str, str] = {
    "en-IN": """
Hello.
How are you?
I am fine.
Thank you.
See you again.
My name is Asha.
What is your name?
I am from Hyderabad.
I am happy to meet you.
Please speak slowly.
Please give me water.
I am hungry.
One tea, please.
The food is very good.
Please bring the bill.
Where is the railway station?
How far is it?
When will the bus come?
Turn left.
Please stop here.
How much is this?
This is very expensive.
Please reduce the price a little.
I want this.
I don't want this.
Please help me.
I did not understand.
Please say it again.
Call a doctor.
No problem.
""",
    "hi-IN": """
नमस्ते। | namaste
आप कैसे हैं? | aap kaise hain?
मैं ठीक हूँ। | main theek hoon
धन्यवाद। | dhanyavaad
फिर मिलेंगे। | phir milenge
मेरा नाम आशा है। | mera naam Asha hai
आपका नाम क्या है? | aapka naam kya hai?
मैं हैदराबाद से हूँ। | main Hyderabad se hoon
आपसे मिलकर खुशी हुई। | aapse milkar khushi hui
कृपया धीरे बोलिए। | kripaya dheere boliye
कृपया मुझे पानी दीजिए। | kripaya mujhe paani deejiye
मुझे भूख लगी है। | mujhe bhookh lagi hai
एक चाय दीजिए। | ek chai deejiye
खाना बहुत अच्छा है। | khaana bahut achchha hai
कृपया बिल लाइए। | kripaya bill laaiye
रेलवे स्टेशन कहाँ है? | railway station kahaan hai?
यह कितनी दूर है? | yah kitni door hai?
बस कब आएगी? | bus kab aayegi?
बाएँ मुड़िए। | baayen mudiye
कृपया यहाँ रुकिए। | kripaya yahaan rukiye
यह कितने का है? | yah kitne ka hai?
यह बहुत महँगा है। | yah bahut mahanga hai
कृपया दाम थोड़ा कम कीजिए। | kripaya daam thoda kam keejiye
मुझे यह चाहिए। | mujhe yah chaahiye
मुझे यह नहीं चाहिए। | mujhe yah nahin chaahiye
कृपया मेरी मदद कीजिए। | kripaya meri madad keejiye
मुझे समझ नहीं आया। | mujhe samajh nahin aaya
कृपया फिर से कहिए। | kripaya phir se kahiye
डॉक्टर को बुलाइए। | doctor ko bulaaiye
कोई बात नहीं। | koi baat nahin
""",
    "te-IN": """
నమస్కారం. | namaskaaram
మీరు ఎలా ఉన్నారు? | meeru elaa unnaaru?
నేను బాగున్నాను. | nenu baagunnaanu
ధన్యవాదాలు. | dhanyavaadaalu
మళ్ళీ కలుద్దాం. | mallee kaluddaam
నా పేరు ఆశ. | naa peru Asha
మీ పేరు ఏమిటి? | mee peru emiti?
నేను హైదరాబాద్ నుండి వచ్చాను. | nenu Hyderabad nundi vachchaanu
మిమ్మల్ని కలవడం సంతోషంగా ఉంది. | mimmalni kalavadam santoshangaa undi
దయచేసి నెమ్మదిగా మాట్లాడండి. | dayachesi nemmadigaa maatlaadandi
దయచేసి నాకు నీళ్ళు ఇవ్వండి. | dayachesi naaku neellu ivvandi
నాకు ఆకలిగా ఉంది. | naaku aakaligaa undi
ఒక టీ ఇవ్వండి. | oka tea ivvandi
భోజనం చాలా బాగుంది. | bhojanam chaalaa baagundi
దయచేసి బిల్లు తీసుకురండి. | dayachesi billu teesukurandi
రైల్వే స్టేషన్ ఎక్కడ ఉంది? | railway station ekkada undi?
అది ఎంత దూరం? | adi enta dooram?
బస్సు ఎప్పుడు వస్తుంది? | bassu eppudu vastundi?
ఎడమ వైపు తిరగండి. | edama vaipu tiragandi
దయచేసి ఇక్కడ ఆపండి. | dayachesi ikkada aapandi
ఇది ఎంత? | idi enta?
ఇది చాలా ఖరీదైనది. | idi chaalaa khareedainadi
దయచేసి ధర కొంచెం తగ్గించండి. | dayachesi dhara konchem tagginchandi
నాకు ఇది కావాలి. | naaku idi kaavaali
నాకు ఇది వద్దు. | naaku idi vaddu
దయచేసి నాకు సహాయం చేయండి. | dayachesi naaku sahaayam cheyandi
నాకు అర్థం కాలేదు. | naaku artham kaaledu
దయచేసి మళ్ళీ చెప్పండి. | dayachesi mallee cheppandi
డాక్టర్‌ని పిలవండి. | doctor-ni pilavandi
పర్వాలేదు. | parvaaledu
""",
    "ta-IN": """
வணக்கம். | vanakkam
நீங்கள் எப்படி இருக்கிறீர்கள்? | neengal eppadi irukkireergal?
நான் நன்றாக இருக்கிறேன். | naan nandraaga irukkiren
நன்றி. | nandri
மீண்டும் சந்திப்போம். | meendum sandhippom
என் பெயர் ஆஷா. | en peyar Asha
உங்கள் பெயர் என்ன? | ungal peyar enna?
நான் ஹைதராபாத்தில் இருந்து வருகிறேன். | naan Hyderabad-il irundhu varugiren
உங்களைச் சந்தித்ததில் மகிழ்ச்சி. | ungalai sandhiththadhil magizhchi
தயவுசெய்து மெதுவாகப் பேசுங்கள். | dhayavuseydhu medhuvaaga pesungal
தயவுசெய்து எனக்குத் தண்ணீர் கொடுங்கள். | dhayavuseydhu enakku thanneer kodungal
எனக்குப் பசிக்கிறது. | enakku pasikkiradhu
ஒரு டீ கொடுங்கள். | oru tea kodungal
சாப்பாடு மிகவும் நன்றாக இருக்கிறது. | saappaadu migavum nandraaga irukkiradhu
தயவுசெய்து பில் கொண்டு வாருங்கள். | dhayavuseydhu bill kondu vaarungal
ரயில் நிலையம் எங்கே இருக்கிறது? | rayil nilaiyam enge irukkiradhu?
அது எவ்வளவு தூரம்? | adhu evvalavu dhooram?
பேருந்து எப்போது வரும்? | perundhu eppodhu varum?
இடது பக்கம் திரும்புங்கள். | idadhu pakkam thirumbungal
தயவுசெய்து இங்கே நிறுத்துங்கள். | dhayavuseydhu inge niruththungal
இதன் விலை என்ன? | idhan vilai enna?
இது மிகவும் விலை அதிகம். | idhu migavum vilai adhigam
தயவுசெய்து விலையைக் கொஞ்சம் குறையுங்கள். | dhayavuseydhu vilaiyai konjam kuraiyungal
எனக்கு இது வேண்டும். | enakku idhu vendum
எனக்கு இது வேண்டாம். | enakku idhu vendaam
தயவுசெய்து எனக்கு உதவுங்கள். | dhayavuseydhu enakku udhavungal
எனக்குப் புரியவில்லை. | enakku puriyavillai
தயவுசெய்து மீண்டும் சொல்லுங்கள். | dhayavuseydhu meendum sollungal
மருத்துவரை அழையுங்கள். | maruththuvarai azhaiyungal
பரவாயில்லை. | paravaayillai
""",
    "kn-IN": """
ನಮಸ್ಕಾರ. | namaskaara
ನೀವು ಹೇಗಿದ್ದೀರಿ? | neevu hegiddeeri?
ನಾನು ಚೆನ್ನಾಗಿದ್ದೇನೆ. | naanu chennaagiddene
ಧನ್ಯವಾದಗಳು. | dhanyavaadagalu
ಮತ್ತೆ ಸಿಗೋಣ. | matte sigona
ನನ್ನ ಹೆಸರು ಆಶಾ. | nanna hesaru Asha
ನಿಮ್ಮ ಹೆಸರೇನು? | nimma hesarenu?
ನಾನು ಹೈದರಾಬಾದ್‌ನಿಂದ ಬಂದಿದ್ದೇನೆ. | naanu Hyderabad-ninda bandiddene
ನಿಮ್ಮನ್ನು ಭೇಟಿಯಾಗಿ ಸಂತೋಷವಾಯಿತು. | nimmannu bhetiyaagi santoshavaayitu
ದಯವಿಟ್ಟು ನಿಧಾನವಾಗಿ ಮಾತನಾಡಿ. | dayavittu nidhaanavaagi maatanaadi
ದಯವಿಟ್ಟು ನನಗೆ ನೀರು ಕೊಡಿ. | dayavittu nanage neeru kodi
ನನಗೆ ಹಸಿವಾಗಿದೆ. | nanage hasivaagide
ಒಂದು ಟೀ ಕೊಡಿ. | ondu tea kodi
ಊಟ ತುಂಬಾ ಚೆನ್ನಾಗಿದೆ. | oota tumbaa chennaagide
ದಯವಿಟ್ಟು ಬಿಲ್ ತನ್ನಿ. | dayavittu bill tanni
ರೈಲು ನಿಲ್ದಾಣ ಎಲ್ಲಿದೆ? | railu nildaana ellide?
ಅದು ಎಷ್ಟು ದೂರ? | adu eshtu doora?
ಬಸ್ ಯಾವಾಗ ಬರುತ್ತದೆ? | bus yaavaaga baruttade?
ಎಡಕ್ಕೆ ತಿರುಗಿ. | edakke tirugi
ದಯವಿಟ್ಟು ಇಲ್ಲಿ ನಿಲ್ಲಿಸಿ. | dayavittu illi nillisi
ಇದರ ಬೆಲೆ ಎಷ್ಟು? | idara bele eshtu?
ಇದು ತುಂಬಾ ದುಬಾರಿ. | idu tumbaa dubaari
ದಯವಿಟ್ಟು ಬೆಲೆ ಸ್ವಲ್ಪ ಕಡಿಮೆ ಮಾಡಿ. | dayavittu bele svalpa kadime maadi
ನನಗೆ ಇದು ಬೇಕು. | nanage idu beku
ನನಗೆ ಇದು ಬೇಡ. | nanage idu beda
ದಯವಿಟ್ಟು ನನಗೆ ಸಹಾಯ ಮಾಡಿ. | dayavittu nanage sahaaya maadi
ನನಗೆ ಅರ್ಥವಾಗಲಿಲ್ಲ. | nanage arthavaagalilla
ದಯವಿಟ್ಟು ಮತ್ತೆ ಹೇಳಿ. | dayavittu matte heli
ವೈದ್ಯರನ್ನು ಕರೆಯಿರಿ. | vaidyarannu kareyiri
ಪರವಾಗಿಲ್ಲ. | paravaagilla
""",
    "ml-IN": """
നമസ്കാരം. | namaskaaram
നിങ്ങൾക്ക് സുഖമാണോ? | ningalkku sukhamaano?
എനിക്ക് സുഖമാണ്. | enikku sukhamaanu
നന്ദി. | nandi
വീണ്ടും കാണാം. | veendum kaanaam
എന്റെ പേര് ആശ എന്നാണ്. | ente peru Asha ennaanu
നിങ്ങളുടെ പേര് എന്താണ്? | ningalude peru enthaanu?
ഞാൻ ഹൈദരാബാദിൽ നിന്നാണ്. | njaan Hyderabad-il ninnaanu
നിങ്ങളെ കണ്ടതിൽ സന്തോഷം. | ningale kandathil santhosham
ദയവായി പതുക്കെ സംസാരിക്കൂ. | dayavaayi pathukke samsaarikkoo
ദയവായി എനിക്ക് വെള്ളം തരൂ. | dayavaayi enikku vellam tharoo
എനിക്ക് വിശക്കുന്നു. | enikku vishakkunnu
ഒരു ചായ തരൂ. | oru chaaya tharoo
ഭക്ഷണം വളരെ നല്ലതാണ്. | bhakshanam valare nallathaanu
ദയവായി ബിൽ കൊണ്ടുവരൂ. | dayavaayi bill konduvaroo
റെയിൽവേ സ്റ്റേഷൻ എവിടെയാണ്? | railway station evideyaanu?
അത് എത്ര ദൂരമാണ്? | athu ethra dooramaanu?
ബസ് എപ്പോൾ വരും? | bus eppol varum?
ഇടത്തോട്ട് തിരിയൂ. | idaththottu thiriyoo
ദയവായി ഇവിടെ നിർത്തൂ. | dayavaayi ivide nirththoo
ഇതിന് എത്രയാണ് വില? | ithinu ethrayaanu vila?
ഇതിന് വളരെ വില കൂടുതലാണ്. | ithinu valare vila kooduthalaanu
ദയവായി വില കുറച്ച് കുറയ്ക്കൂ. | dayavaayi vila kurachu kuraykkoo
എനിക്ക് ഇത് വേണം. | enikku ithu venam
എനിക്ക് ഇത് വേണ്ട. | enikku ithu venda
ദയവായി എന്നെ സഹായിക്കൂ. | dayavaayi enne sahaayikkoo
എനിക്ക് മനസ്സിലായില്ല. | enikku manassilaayilla
ദയവായി വീണ്ടും പറയൂ. | dayavaayi veendum parayoo
ഡോക്ടറെ വിളിക്കൂ. | doctor-e vilikkoo
സാരമില്ല. | saaramilla
""",
    "bn-IN": """
নমস্কার। | nomoshkar
আপনি কেমন আছেন? | apni kemon achhen?
আমি ভালো আছি। | ami bhalo achhi
ধন্যবাদ। | dhonnobad
আবার দেখা হবে। | abar dekha hobe
আমার নাম আশা। | amar naam Asha
আপনার নাম কী? | apnar naam ki?
আমি হায়দরাবাদ থেকে এসেছি। | ami Hyderabad theke eshechhi
আপনার সঙ্গে দেখা হয়ে ভালো লাগল। | apnar shonge dekha hoye bhalo laglo
দয়া করে আস্তে বলুন। | doya kore aste bolun
দয়া করে আমাকে জল দিন। | doya kore amake jol din
আমার খিদে পেয়েছে। | amar khide peyechhe
একটা চা দিন। | ekta cha din
খাবারটা খুব ভালো। | khabarta khub bhalo
দয়া করে বিলটা আনুন। | doya kore bill-ta anun
রেল স্টেশন কোথায়? | rail station kothay?
এটা কত দূর? | eta koto dur?
বাস কখন আসবে? | bus kokhon ashbe?
বাঁ দিকে ঘুরুন। | ba dike ghurun
দয়া করে এখানে থামুন। | doya kore ekhane thamun
এটার দাম কত? | etar daam koto?
এটার দাম খুব বেশি। | etar daam khub beshi
দয়া করে দাম একটু কমান। | doya kore daam ektu koman
আমার এটা চাই। | amar eta chai
আমার এটা চাই না। | amar eta chai na
দয়া করে আমাকে সাহায্য করুন। | doya kore amake shahajjo korun
আমি বুঝতে পারিনি। | ami bujhte parini
দয়া করে আবার বলুন। | doya kore abar bolun
ডাক্তার ডাকুন। | daktar dakun
কোনো সমস্যা নেই। | kono shomossha nei
""",
    "mr-IN": """
नमस्कार. | namaskaar
तुम्ही कसे आहात? | tumhi kase aahaat?
मी ठीक आहे. | mee theek aahe
धन्यवाद. | dhanyavaad
पुन्हा भेटू. | punhaa bhetoo
माझे नाव आशा आहे. | maajhe naav Asha aahe
तुमचे नाव काय आहे? | tumche naav kaay aahe?
मी हैदराबादहून आहे. | mee Hyderabad-hoon aahe
तुम्हाला भेटून आनंद झाला. | tumhaalaa bhetoon aanand jhaalaa
कृपया हळू बोला. | krupayaa haloo bolaa
कृपया मला पाणी द्या. | krupayaa malaa paanee dyaa
मला भूक लागली आहे. | malaa bhook laaglee aahe
एक चहा द्या. | ek chahaa dyaa
जेवण खूप छान आहे. | jevan khoop chhaan aahe
कृपया बिल आणा. | krupayaa bill aanaa
रेल्वे स्टेशन कुठे आहे? | railway station kuthe aahe?
ते किती दूर आहे? | te kitee door aahe?
बस कधी येईल? | bus kadhee yeeel?
डावीकडे वळा. | daaveekade valaa
कृपया इथे थांबा. | krupayaa ithe thaambaa
हे कितीला आहे? | he kiteelaa aahe?
हे खूप महाग आहे. | he khoop mahaag aahe
कृपया किंमत थोडी कमी करा. | krupayaa kimmat thodee kamee karaa
मला हे हवे आहे. | malaa he have aahe
मला हे नको. | malaa he nako
कृपया मला मदत करा. | krupayaa malaa madat karaa
मला समजले नाही. | malaa samajle naahee
कृपया पुन्हा सांगा. | krupayaa punhaa saangaa
डॉक्टरांना बोलवा. | doctor-aannaa bolvaa
काही हरकत नाही. | kaahee harkat naahee
""",
    "gu-IN": """
નમસ્તે. | namaste
તમે કેમ છો? | tame kem chho?
હું મજામાં છું. | hu majaamaa chhu
આભાર. | aabhaar
ફરી મળીશું. | faree maleeshu
મારું નામ આશા છે. | maaru naam Asha chhe
તમારું નામ શું છે? | tamaaru naam shu chhe?
હું હૈદરાબાદથી છું. | hu Hyderabad-thee chhu
તમને મળીને આનંદ થયો. | tamne maleene aanand thayo
કૃપા કરીને ધીમે બોલો. | krupaa kareene dheeme bolo
કૃપા કરીને મને પાણી આપો. | krupaa kareene mane paanee aapo
મને ભૂખ લાગી છે. | mane bhookh laagee chhe
એક ચા આપો. | ek chaa aapo
જમવાનું બહુ સરસ છે. | jamvaanu bahu saras chhe
કૃપા કરીને બિલ લાવો. | krupaa kareene bill laavo
રેલવે સ્ટેશન ક્યાં છે? | railway station kyaa chhe?
તે કેટલું દૂર છે? | te ketlu door chhe?
બસ ક્યારે આવશે? | bus kyaare aavshe?
ડાબી બાજુ વળો. | daabee baaju valo
કૃપા કરીને અહીં ઊભા રહો. | krupaa kareene ahee oobhaa raho
આ કેટલાનું છે? | aa ketlaanu chhe?
આ બહુ મોંઘું છે. | aa bahu mongu chhe
કૃપા કરીને ભાવ થોડો ઓછો કરો. | krupaa kareene bhaav thodo ochho karo
મને આ જોઈએ છે. | mane aa joeee chhe
મને આ નથી જોઈતું. | mane aa nathee joeetu
કૃપા કરીને મને મદદ કરો. | krupaa kareene mane madad karo
મને સમજાયું નહીં. | mane samjaayu nahee
કૃપા કરીને ફરીથી કહો. | krupaa kareene fareethee kaho
ડૉક્ટરને બોલાવો. | doctor-ne bolaavo
કંઈ વાંધો નહીં. | kai vaandho nahee
""",
    "pa-IN": """
ਸਤ ਸ੍ਰੀ ਅਕਾਲ। | sat sri akaal
ਤੁਸੀਂ ਕਿਵੇਂ ਹੋ? | tusee kiven ho?
ਮੈਂ ਠੀਕ ਹਾਂ। | main theek haan
ਧੰਨਵਾਦ। | dhannvaad
ਫਿਰ ਮਿਲਾਂਗੇ। | phir milaange
ਮੇਰਾ ਨਾਮ ਆਸ਼ਾ ਹੈ। | mera naam Asha hai
ਤੁਹਾਡਾ ਨਾਮ ਕੀ ਹੈ? | tuhaada naam kee hai?
ਮੈਂ ਹੈਦਰਾਬਾਦ ਤੋਂ ਹਾਂ। | main Hyderabad ton haan
ਤੁਹਾਨੂੰ ਮਿਲ ਕੇ ਖੁਸ਼ੀ ਹੋਈ। | tuhaanoo mil ke khushee hoee
ਕਿਰਪਾ ਕਰਕੇ ਹੌਲੀ ਬੋਲੋ। | kirpaa karke haulee bolo
ਕਿਰਪਾ ਕਰਕੇ ਮੈਨੂੰ ਪਾਣੀ ਦਿਓ। | kirpaa karke mainoo paanee dio
ਮੈਨੂੰ ਭੁੱਖ ਲੱਗੀ ਹੈ। | mainoo bhukkh laggee hai
ਇੱਕ ਚਾਹ ਦਿਓ। | ikk chaah dio
ਖਾਣਾ ਬਹੁਤ ਵਧੀਆ ਹੈ। | khaana bahut vadheea hai
ਕਿਰਪਾ ਕਰਕੇ ਬਿੱਲ ਲਿਆਓ। | kirpaa karke bill liaao
ਰੇਲਵੇ ਸਟੇਸ਼ਨ ਕਿੱਥੇ ਹੈ? | railway station kitthe hai?
ਇਹ ਕਿੰਨੀ ਦੂਰ ਹੈ? | ih kinnee door hai?
ਬੱਸ ਕਦੋਂ ਆਵੇਗੀ? | bus kadon aavegee?
ਖੱਬੇ ਮੁੜੋ। | khabbe mudo
ਕਿਰਪਾ ਕਰਕੇ ਇੱਥੇ ਰੁਕੋ। | kirpaa karke itthe ruko
ਇਹ ਕਿੰਨੇ ਦਾ ਹੈ? | ih kinne da hai?
ਇਹ ਬਹੁਤ ਮਹਿੰਗਾ ਹੈ। | ih bahut mahinga hai
ਕਿਰਪਾ ਕਰਕੇ ਕੀਮਤ ਥੋੜ੍ਹੀ ਘਟਾਓ। | kirpaa karke keemat thodhee ghataao
ਮੈਨੂੰ ਇਹ ਚਾਹੀਦਾ ਹੈ। | mainoo ih chaaheeda hai
ਮੈਨੂੰ ਇਹ ਨਹੀਂ ਚਾਹੀਦਾ। | mainoo ih naheen chaaheeda
ਕਿਰਪਾ ਕਰਕੇ ਮੇਰੀ ਮਦਦ ਕਰੋ। | kirpaa karke meree madad karo
ਮੈਨੂੰ ਸਮਝ ਨਹੀਂ ਆਈ। | mainoo samajh naheen aaee
ਕਿਰਪਾ ਕਰਕੇ ਦੁਬਾਰਾ ਕਹੋ। | kirpaa karke dubaara kaho
ਡਾਕਟਰ ਨੂੰ ਬੁਲਾਓ। | doctor noo bulaao
ਕੋਈ ਗੱਲ ਨਹੀਂ। | koee gall naheen
""",
    "od-IN": """
ନମସ୍କାର। | namaskaara
ଆପଣ କେମିତି ଅଛନ୍ତି? | aapana kemiti achhanti?
ମୁଁ ଭଲ ଅଛି। | mun bhala achhi
ଧନ୍ୟବାଦ। | dhanyabaada
ପୁଣି ଦେଖା ହେବ। | puni dekhaa heba
ମୋ ନାମ ଆଶା। | mo naama Asha
ଆପଣଙ୍କ ନାମ କ'ଣ? | aapananka naama kana?
ମୁଁ ହାଇଦ୍ରାବାଦରୁ ଆସିଛି। | mun Hyderabad-ru aasichhi
ଆପଣଙ୍କୁ ଭେଟି ଖୁସି ଲାଗିଲା। | aapananku bheti khusi laagilaa
ଦୟାକରି ଧୀରେ କୁହନ୍ତୁ। | dayaakari dheere kuhantu
ଦୟାକରି ମୋତେ ପାଣି ଦିଅନ୍ତୁ। | dayaakari mote paani diantu
ମୋତେ ଭୋକ ଲାଗୁଛି। | mote bhoka laaguchhi
ଗୋଟିଏ ଚା ଦିଅନ୍ତୁ। | gotie chaa diantu
ଖାଦ୍ୟ ବହୁତ ଭଲ ଅଛି। | khaadya bahuta bhala achhi
ଦୟାକରି ବିଲ୍ ଆଣନ୍ତୁ। | dayaakari bill aanantu
ରେଳ ଷ୍ଟେସନ କେଉଁଠି ଅଛି? | rela station keunthi achhi?
ଏହା କେତେ ଦୂର? | ehaa kete doora?
ବସ୍ କେତେବେଳେ ଆସିବ? | bus ketebele aasiba?
ବାମକୁ ବୁଲନ୍ତୁ। | baamaku bulantu
ଦୟାକରି ଏଠାରେ ରୁହନ୍ତୁ। | dayaakari ethaare ruhantu
ଏହାର ଦାମ କେତେ? | ehaara daama kete?
ଏହା ବହୁତ ମହଙ୍ଗା। | ehaa bahuta mahangaa
ଦୟାକରି ଦାମ ଟିକେ କମାନ୍ତୁ। | dayaakari daama tike kamaantu
ମୋର ଏହା ଦରକାର। | mora ehaa darakaara
ମୋର ଏହା ଦରକାର ନାହିଁ। | mora ehaa darakaara naahin
ଦୟାକରି ମୋତେ ସାହାଯ୍ୟ କରନ୍ତୁ। | dayaakari mote saahaajya karantu
ମୁଁ ବୁଝିପାରିଲି ନାହିଁ। | mun bujhipaarili naahin
ଦୟାକରି ପୁଣି ଥରେ କୁହନ୍ତୁ। | dayaakari puni thare kuhantu
ଡାକ୍ତରଙ୍କୁ ଡାକନ୍ତୁ। | daaktaranku daakantu
କିଛି ଅସୁବିଧା ନାହିଁ। | kichhi asubidhaa naahin
""",
}


def _entry(line: str) -> dict[str, str]:
    text, _, romanization = line.partition("|")
    return {"text": text.strip(), "romanization": romanization.strip()}


def _pair(ids: list[str], lines: list[str]) -> dict[str, dict[str, str]]:
    if len(ids) != len(lines):
        raise ValueError(f"Expected {len(ids)} entries, found {len(lines)}: {lines[0]}")
    return {phrase_id: _entry(line) for phrase_id, line in zip(ids, lines)}


def _entries(code: str) -> dict[str, dict[str, str]]:
    entries = _pair(_SENTENCE_IDS, _RAW[code].strip().splitlines())
    for unit_id, ids in WORD_IDS.items():
        entries |= _pair(ids, WORDS[code][unit_id].split(";"))
    return {phrase_id: entries[phrase_id] for phrase_id in PHRASE_IDS}


PHRASES: dict[str, dict[str, dict[str, str]]] = {code: _entries(code) for code in LANGUAGES}


def _note(unit_id: str, target: str) -> str | None:
    if unit_id == "greetings":
        return POLITENESS[target]
    if unit_id == "introductions":
        return WORD_ORDER_ENGLISH if target == "en-IN" else WORD_ORDER
    return None


def phrase_view(phrase_id: str, target: str, base: str) -> dict:
    """One phrase as a learner sees it: the target language, with its meaning in the base language."""
    entry = PHRASES[target][phrase_id]
    return {
        "id": phrase_id,
        "unit_id": UNIT_OF[phrase_id],
        "text": entry["text"],
        "romanization": entry["romanization"],
        "meaning": PHRASES[base][phrase_id]["text"],
    }


def course_view(target: str, base: str) -> list[dict]:
    return [
        {"id": unit["id"], "title": unit["title"], "summary": unit["summary"], "kind": unit["kind"],
         "note": _note(unit["id"], target),
         "phrases": [phrase_view(phrase_id, target, base) for phrase_id in unit["phrases"]]}
        for unit in UNITS
    ]
