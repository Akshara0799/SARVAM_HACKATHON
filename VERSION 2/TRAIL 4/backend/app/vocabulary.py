"""Word units: ``native text|romanization``, separated by semicolons.

Every language lists the same words in the same order as WORD_IDS. English has no romanization.
"""

WORD_IDS: dict[str, list[str]] = {
    "numbers": ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"],
    "family": ["mother", "father", "elder_brother", "younger_brother", "elder_sister", "younger_sister", "son", "daughter"],
    "food_words": ["water", "rice", "milk", "fruit", "vegetable", "egg", "fish", "salt"],
    "colours": ["red", "blue", "green", "yellow", "white", "black", "big", "small"],
    "days": ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "today"],
    "places": ["house", "school", "hospital", "market", "shop", "temple", "road", "village"],
    "body": ["head", "eye", "ear", "nose", "tooth", "hand", "leg", "stomach"],
}

WORDS: dict[str, dict[str, str]] = {
    "en-IN": {
        "numbers": "One;Two;Three;Four;Five;Six;Seven;Eight;Nine;Ten",
        "family": "Mother;Father;Elder brother;Younger brother;Elder sister;Younger sister;Son;Daughter",
        "food_words": "Water;Rice;Milk;Fruit;Vegetable;Egg;Fish;Salt",
        "colours": "Red;Blue;Green;Yellow;White;Black;Big;Small",
        "days": "Monday;Tuesday;Wednesday;Thursday;Friday;Saturday;Sunday;Today",
        "places": "House;School;Hospital;Market;Shop;Temple;Road;Village",
        "body": "Head;Eye;Ear;Nose;Tooth;Hand;Leg;Stomach",
    },
    "hi-IN": {
        "numbers": "एक|ek;दो|do;तीन|teen;चार|chaar;पाँच|paanch;छह|chhah;सात|saat;आठ|aath;नौ|nau;दस|das",
        "family": "माँ|maan;पिता|pita;बड़ा भाई|bada bhai;छोटा भाई|chhota bhai;बड़ी बहन|badi bahan;छोटी बहन|chhoti bahan;बेटा|beta;बेटी|beti",
        "food_words": "पानी|paani;चावल|chaaval;दूध|doodh;फल|phal;सब्ज़ी|sabzi;अंडा|anda;मछली|machhli;नमक|namak",
        "colours": "लाल|laal;नीला|neela;हरा|hara;पीला|peela;सफ़ेद|safed;काला|kaala;बड़ा|bada;छोटा|chhota",
        "days": "सोमवार|somvaar;मंगलवार|mangalvaar;बुधवार|budhvaar;गुरुवार|guruvaar;शुक्रवार|shukravaar;शनिवार|shanivaar;रविवार|ravivaar;आज|aaj",
        "places": "घर|ghar;स्कूल|school;अस्पताल|aspataal;बाज़ार|baazaar;दुकान|dukaan;मंदिर|mandir;सड़क|sadak;गाँव|gaanv",
        "body": "सिर|sir;आँख|aankh;कान|kaan;नाक|naak;दाँत|daant;हाथ|haath;पैर|pair;पेट|pet",
    },
    "te-IN": {
        "numbers": "ఒకటి|okati;రెండు|rendu;మూడు|moodu;నాలుగు|naalugu;ఐదు|aidu;ఆరు|aaru;ఏడు|edu;ఎనిమిది|enimidi;తొమ్మిది|tommidi;పది|padi",
        "family": "అమ్మ|amma;నాన్న|naanna;అన్నయ్య|annayya;తమ్ముడు|tammudu;అక్క|akka;చెల్లెలు|chellelu;కొడుకు|koduku;కూతురు|kooturu",
        "food_words": "నీళ్ళు|neellu;అన్నం|annam;పాలు|paalu;పండు|pandu;కూరగాయ|kooragaaya;గుడ్డు|guddu;చేప|chepa;ఉప్పు|uppu",
        "colours": "ఎరుపు|erupu;నీలం|neelam;ఆకుపచ్చ|aakupachcha;పసుపు|pasupu;తెలుపు|telupu;నలుపు|nalupu;పెద్ద|pedda;చిన్న|chinna",
        "days": "సోమవారం|somavaaram;మంగళవారం|mangalavaaram;బుధవారం|budhavaaram;గురువారం|guruvaaram;శుక్రవారం|shukravaaram;శనివారం|shanivaaram;ఆదివారం|aadivaaram;ఈ రోజు|ee roju",
        "places": "ఇల్లు|illu;బడి|badi;ఆసుపత్రి|aasupatri;మార్కెట్|market;దుకాణం|dukaanam;గుడి|gudi;రోడ్డు|roddu;ఊరు|ooru",
        "body": "తల|tala;కన్ను|kannu;చెవి|chevi;ముక్కు|mukku;పన్ను|pannu;చెయ్యి|cheyyi;కాలు|kaalu;పొట్ట|potta",
    },
    "ta-IN": {
        "numbers": "ஒன்று|ondru;இரண்டு|irandu;மூன்று|moondru;நான்கு|naangu;ஐந்து|aindhu;ஆறு|aaru;ஏழு|ezhu;எட்டு|ettu;ஒன்பது|onbadhu;பத்து|paththu",
        "family": "அம்மா|amma;அப்பா|appa;அண்ணன்|annan;தம்பி|thambi;அக்கா|akka;தங்கை|thangai;மகன்|magan;மகள்|magal",
        "food_words": "தண்ணீர்|thanneer;சாதம்|saadham;பால்|paal;பழம்|pazham;காய்கறி|kaaykari;முட்டை|muttai;மீன்|meen;உப்பு|uppu",
        "colours": "சிவப்பு|sivappu;நீலம்|neelam;பச்சை|pachai;மஞ்சள்|manjal;வெள்ளை|vellai;கருப்பு|karuppu;பெரிய|periya;சிறிய|siriya",
        "days": "திங்கள்|thingal;செவ்வாய்|sevvaay;புதன்|pudhan;வியாழன்|viyaazhan;வெள்ளி|velli;சனி|sani;ஞாயிறு|nyaayiru;இன்று|indru",
        "places": "வீடு|veedu;பள்ளி|palli;மருத்துவமனை|maruththuvamanai;சந்தை|sandhai;கடை|kadai;கோயில்|koyil;சாலை|saalai;கிராமம்|giraamam",
        "body": "தலை|thalai;கண்|kan;காது|kaadhu;மூக்கு|mookku;பல்|pal;கை|kai;கால்|kaal;வயிறு|vayiru",
    },
    "kn-IN": {
        "numbers": "ಒಂದು|ondu;ಎರಡು|eradu;ಮೂರು|mooru;ನಾಲ್ಕು|naalku;ಐದು|aidu;ಆರು|aaru;ಏಳು|elu;ಎಂಟು|entu;ಒಂಬತ್ತು|ombattu;ಹತ್ತು|hattu",
        "family": "ಅಮ್ಮ|amma;ಅಪ್ಪ|appa;ಅಣ್ಣ|anna;ತಮ್ಮ|tamma;ಅಕ್ಕ|akka;ತಂಗಿ|tangi;ಮಗ|maga;ಮಗಳು|magalu",
        "food_words": "ನೀರು|neeru;ಅನ್ನ|anna;ಹಾಲು|haalu;ಹಣ್ಣು|hannu;ತರಕಾರಿ|tarakaari;ಮೊಟ್ಟೆ|motte;ಮೀನು|meenu;ಉಪ್ಪು|uppu",
        "colours": "ಕೆಂಪು|kempu;ನೀಲಿ|neeli;ಹಸಿರು|hasiru;ಹಳದಿ|haladi;ಬಿಳಿ|bili;ಕಪ್ಪು|kappu;ದೊಡ್ಡ|dodda;ಚಿಕ್ಕ|chikka",
        "days": "ಸೋಮವಾರ|somavaara;ಮಂಗಳವಾರ|mangalavaara;ಬುಧವಾರ|budhavaara;ಗುರುವಾರ|guruvaara;ಶುಕ್ರವಾರ|shukravaara;ಶನಿವಾರ|shanivaara;ಭಾನುವಾರ|bhaanuvaara;ಇಂದು|indu",
        "places": "ಮನೆ|mane;ಶಾಲೆ|shaale;ಆಸ್ಪತ್ರೆ|aaspatre;ಮಾರುಕಟ್ಟೆ|maarukatte;ಅಂಗಡಿ|angadi;ದೇವಸ್ಥಾನ|devasthaana;ರಸ್ತೆ|raste;ಹಳ್ಳಿ|halli",
        "body": "ತಲೆ|tale;ಕಣ್ಣು|kannu;ಕಿವಿ|kivi;ಮೂಗು|moogu;ಹಲ್ಲು|hallu;ಕೈ|kai;ಕಾಲು|kaalu;ಹೊಟ್ಟೆ|hotte",
    },
    "ml-IN": {
        "numbers": "ഒന്ന്|onnu;രണ്ട്|randu;മൂന്ന്|moonnu;നാല്|naalu;അഞ്ച്|anchu;ആറ്|aaru;ഏഴ്|ezhu;എട്ട്|ettu;ഒമ്പത്|ombathu;പത്ത്|paththu",
        "family": "അമ്മ|amma;അച്ഛൻ|achchhan;ചേട്ടൻ|chettan;അനിയൻ|aniyan;ചേച്ചി|chechi;അനിയത്തി|aniyaththi;മകൻ|makan;മകൾ|makal",
        "food_words": "വെള്ളം|vellam;ചോറ്|choru;പാൽ|paal;പഴം|pazham;പച്ചക്കറി|pachakkari;മുട്ട|mutta;മീൻ|meen;ഉപ്പ്|uppu",
        "colours": "ചുവപ്പ്|chuvappu;നീല|neela;പച്ച|pacha;മഞ്ഞ|manja;വെള്ള|vella;കറുപ്പ്|karuppu;വലിയ|valiya;ചെറിയ|cheriya",
        "days": "തിങ്കൾ|thinkal;ചൊവ്വ|chovva;ബുധൻ|budhan;വ്യാഴം|vyaazham;വെള്ളി|velli;ശനി|shani;ഞായർ|njaayar;ഇന്ന്|innu",
        "places": "വീട്|veedu;സ്കൂൾ|school;ആശുപത്രി|aashupathri;ചന്ത|chantha;കട|kada;ക്ഷേത്രം|kshethram;റോഡ്|road;ഗ്രാമം|graamam",
        "body": "തല|thala;കണ്ണ്|kannu;ചെവി|chevi;മൂക്ക്|mookku;പല്ല്|pallu;കൈ|kai;കാൽ|kaal;വയറ്|vayaru",
    },
    "bn-IN": {
        "numbers": "এক|ek;দুই|dui;তিন|tin;চার|char;পাঁচ|panch;ছয়|chhoy;সাত|shat;আট|at;নয়|noy;দশ|dosh",
        "family": "মা|ma;বাবা|baba;দাদা|dada;ছোট ভাই|chhoto bhai;দিদি|didi;ছোট বোন|chhoto bon;ছেলে|chhele;মেয়ে|meye",
        "food_words": "জল|jol;ভাত|bhat;দুধ|dudh;ফল|phol;সবজি|shobji;ডিম|dim;মাছ|machh;নুন|nun",
        "colours": "লাল|lal;নীল|nil;সবুজ|shobuj;হলুদ|holud;সাদা|shada;কালো|kalo;বড়|boro;ছোট|chhoto",
        "days": "সোমবার|shombar;মঙ্গলবার|mongolbar;বুধবার|budhbar;বৃহস্পতিবার|brihoshpotibar;শুক্রবার|shukrobar;শনিবার|shonibar;রবিবার|robibar;আজ|aj",
        "places": "বাড়ি|bari;স্কুল|school;হাসপাতাল|hashpatal;বাজার|bajar;দোকান|dokan;মন্দির|mondir;রাস্তা|rasta;গ্রাম|gram",
        "body": "মাথা|matha;চোখ|chokh;কান|kan;নাক|nak;দাঁত|dant;হাত|hat;পা|pa;পেট|pet",
    },
    "mr-IN": {
        "numbers": "एक|ek;दोन|don;तीन|teen;चार|chaar;पाच|paach;सहा|sahaa;सात|saat;आठ|aath;नऊ|nauu;दहा|dahaa",
        "family": "आई|aaee;वडील|vadeel;मोठा भाऊ|mothaa bhaaoo;लहान भाऊ|lahaan bhaaoo;मोठी बहीण|mothee baheen;लहान बहीण|lahaan baheen;मुलगा|mulgaa;मुलगी|mulgee",
        "food_words": "पाणी|paanee;भात|bhaat;दूध|doodh;फळ|phal;भाजी|bhaajee;अंडे|ande;मासा|maasaa;मीठ|meeth",
        "colours": "लाल|laal;निळा|nilaa;हिरवा|hirvaa;पिवळा|pivlaa;पांढरा|paandhraa;काळा|kaalaa;मोठा|mothaa;लहान|lahaan",
        "days": "सोमवार|somvaar;मंगळवार|mangalvaar;बुधवार|budhvaar;गुरुवार|guruvaar;शुक्रवार|shukravaar;शनिवार|shanivaar;रविवार|ravivaar;आज|aaj",
        "places": "घर|ghar;शाळा|shaalaa;रुग्णालय|rugnaalay;बाजार|baajaar;दुकान|dukaan;मंदिर|mandir;रस्ता|rastaa;गाव|gaav",
        "body": "डोके|doke;डोळा|dolaa;कान|kaan;नाक|naak;दात|daat;हात|haat;पाय|paay;पोट|pot",
    },
    "gu-IN": {
        "numbers": "એક|ek;બે|be;ત્રણ|tran;ચાર|chaar;પાંચ|paanch;છ|chha;સાત|saat;આઠ|aath;નવ|nav;દસ|das",
        "family": "મમ્મી|mammee;પપ્પા|pappaa;મોટો ભાઈ|moto bhaaee;નાનો ભાઈ|naano bhaaee;મોટી બહેન|motee bahen;નાની બહેન|naanee bahen;દીકરો|deekro;દીકરી|deekree",
        "food_words": "પાણી|paanee;ભાત|bhaat;દૂધ|doodh;ફળ|phal;શાક|shaak;ઈંડું|eendu;માછલી|maachhlee;મીઠું|meethu",
        "colours": "લાલ|laal;વાદળી|vaadlee;લીલો|leelo;પીળો|peelo;સફેદ|safed;કાળો|kaalo;મોટો|moto;નાનો|naano",
        "days": "સોમવાર|somvaar;મંગળવાર|mangalvaar;બુધવાર|budhvaar;ગુરુવાર|guruvaar;શુક્રવાર|shukravaar;શનિવાર|shanivaar;રવિવાર|ravivaar;આજે|aaje",
        "places": "ઘર|ghar;શાળા|shaalaa;હોસ્પિટલ|hospital;બજાર|bajaar;દુકાન|dukaan;મંદિર|mandir;રસ્તો|rasto;ગામ|gaam",
        "body": "માથું|maathu;આંખ|aankh;કાન|kaan;નાક|naak;દાંત|daant;હાથ|haath;પગ|pag;પેટ|pet",
    },
    "pa-IN": {
        "numbers": "ਇੱਕ|ikk;ਦੋ|do;ਤਿੰਨ|tinn;ਚਾਰ|chaar;ਪੰਜ|panj;ਛੇ|chhe;ਸੱਤ|satt;ਅੱਠ|atth;ਨੌਂ|naun;ਦਸ|das",
        "family": "ਮਾਂ|maan;ਪਿਤਾ|pitaa;ਵੱਡਾ ਭਰਾ|vaddaa bharaa;ਛੋਟਾ ਭਰਾ|chhotaa bharaa;ਵੱਡੀ ਭੈਣ|vaddee bhain;ਛੋਟੀ ਭੈਣ|chhotee bhain;ਪੁੱਤਰ|puttar;ਧੀ|dhee",
        "food_words": "ਪਾਣੀ|paanee;ਚੌਲ|chaul;ਦੁੱਧ|duddh;ਫਲ|phal;ਸਬਜ਼ੀ|sabzee;ਅੰਡਾ|andaa;ਮੱਛੀ|machhee;ਲੂਣ|loon",
        "colours": "ਲਾਲ|laal;ਨੀਲਾ|neelaa;ਹਰਾ|haraa;ਪੀਲਾ|peelaa;ਚਿੱਟਾ|chittaa;ਕਾਲਾ|kaalaa;ਵੱਡਾ|vaddaa;ਛੋਟਾ|chhotaa",
        "days": "ਸੋਮਵਾਰ|somvaar;ਮੰਗਲਵਾਰ|mangalvaar;ਬੁੱਧਵਾਰ|buddhvaar;ਵੀਰਵਾਰ|veervaar;ਸ਼ੁੱਕਰਵਾਰ|shukkarvaar;ਸ਼ਨੀਵਾਰ|shaneevaar;ਐਤਵਾਰ|aitvaar;ਅੱਜ|ajj",
        "places": "ਘਰ|ghar;ਸਕੂਲ|school;ਹਸਪਤਾਲ|haspataal;ਬਾਜ਼ਾਰ|baazaar;ਦੁਕਾਨ|dukaan;ਮੰਦਰ|mandar;ਸੜਕ|sadak;ਪਿੰਡ|pind",
        "body": "ਸਿਰ|sir;ਅੱਖ|akkh;ਕੰਨ|kann;ਨੱਕ|nakk;ਦੰਦ|dand;ਹੱਥ|hatth;ਲੱਤ|latt;ਪੇਟ|pet",
    },
    "od-IN": {
        "numbers": "ଏକ|eka;ଦୁଇ|dui;ତିନି|tini;ଚାରି|chaari;ପାଞ୍ଚ|paancha;ଛଅ|chhaa;ସାତ|saata;ଆଠ|aatha;ନଅ|naa;ଦଶ|dasha",
        "family": "ମା|maa;ବାପା|baapaa;ବଡ଼ ଭାଇ|bada bhaai;ସାନ ଭାଇ|saana bhaai;ବଡ଼ ଭଉଣୀ|bada bhaunee;ସାନ ଭଉଣୀ|saana bhaunee;ପୁଅ|pua;ଝିଅ|jhia",
        "food_words": "ପାଣି|paani;ଭାତ|bhaata;କ୍ଷୀର|khheera;ଫଳ|phala;ପନିପରିବା|paniparibaa;ଅଣ୍ଡା|andaa;ମାଛ|maachha;ଲୁଣ|luna",
        "colours": "ଲାଲ|laala;ନୀଳ|neela;ସବୁଜ|sabuja;ହଳଦିଆ|haladiaa;ଧଳା|dhalaa;କଳା|kalaa;ବଡ଼|bada;ଛୋଟ|chhota",
        "days": "ସୋମବାର|somabaara;ମଙ୍ଗଳବାର|mangalabaara;ବୁଧବାର|budhabaara;ଗୁରୁବାର|gurubaara;ଶୁକ୍ରବାର|shukrabaara;ଶନିବାର|shanibaara;ରବିବାର|rabibaara;ଆଜି|aaji",
        "places": "ଘର|ghara;ସ୍କୁଲ|school;ଡାକ୍ତରଖାନା|daaktarakhaanaa;ବଜାର|bajaara;ଦୋକାନ|dokaana;ମନ୍ଦିର|mandira;ରାସ୍ତା|raastaa;ଗାଁ|gaan",
        "body": "ମୁଣ୍ଡ|munda;ଆଖି|aakhi;କାନ|kaana;ନାକ|naaka;ଦାନ୍ତ|daanta;ହାତ|haata;ଗୋଡ଼|goda;ପେଟ|peta",
    },
}

# One note on politeness per language, shown with the first unit.
POLITENESS: dict[str, str] = {
    "hi-IN": "This course uses आप (aap), the polite word for you. तुम (tum) is for friends.",
    "te-IN": "This course uses మీరు (meeru), the polite word for you. నువ్వు (nuvvu) is for close friends and children.",
    "ta-IN": "This course uses நீங்கள் (neengal), the polite word for you. நீ (nee) is for close friends and children.",
    "kn-IN": "This course uses ನೀವು (neevu), the polite word for you. ನೀನು (neenu) is for close friends and children.",
    "ml-IN": "This course uses നിങ്ങൾ (ningal) for you. With elders, people often use a family word such as ചേട്ടൻ (chettan) instead.",
    "bn-IN": "This course uses আপনি (apni), the polite word for you. তুমি (tumi) is for friends.",
    "mr-IN": "This course uses तुम्ही (tumhi), the polite word for you. तू (too) is for close friends and children.",
    "gu-IN": "This course uses તમે (tame), the polite word for you. તું (tu) is for close friends and children.",
    "pa-IN": "This course uses ਤੁਸੀਂ (tusee), the polite word for you. ਤੂੰ (too) is for close friends and children.",
    "od-IN": "This course uses ଆପଣ (aapana), the polite word for you. ତୁମେ (tume) is for friends.",
    "en-IN": "English has one word for you. Add please to sound polite.",
}

WORD_ORDER = "The verb usually comes at the end of the sentence, so notice the last word of each phrase."
WORD_ORDER_ENGLISH = "The verb usually comes right after the person: My name is Asha."
