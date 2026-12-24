{let u={
  quizBtn: "Kendini dene", quizEb: "Anladığını sına", qOf: (i, n) => "Soru " + i + " / " + n,
  correct: "✓ Doğru cevap", wrong: "✗ Doğru cevap bu değil", next: "Sonraki soru", finish: "Sonucu göster",
  score: (s, n) => n + " sorudan " + s + " tanesine doğru cevap verdin", great: "Tebrikler, ders sağlam bir şekilde anlaşılmış.", good: "İyi; yanlış yaptığın kartları tekrar gözden geçir.", review: "Haritayı yeniden dolaşıp kendini bir kez daha sınaman faydalı olur.",
  retry: "Testi tekrarla", cont: "Kapanışa geç", back: "Haritaya dön",
  digits: n => String(n)
};u.letters=["A", "B", "C", "D"];window.LESSON={ui:u};}
window.LESSON2 = {
  title: "Tâğuta İbadeti Terk Etmek",
  short: "2 · Terk",
  eb: "Tâğutu inkârın keyfiyeti · İkinci husus",
  h1: "Tâğuta İbadeti Terk Etmek",
  lead: "Dersin etkileşimli haritası: terk ve ictinabın anlamından, şekillerine ve itikadla ilişkisine, oradan delillerine ve meselelerine kadar.",
  root: { id: "root", label: "Tâğuta İbadeti\nTerk Etmek" },
  branches: [
    {
      id: "b1", label: "Dersin Esası",
      children: [
        { id: "b1a", label: "Şeyh Muhammed b. Abdülvehhab'ın sözü",
          card: { tag: "Dersin esası", title: "Tâğutu inkârın keyfiyeti",
            ar: "«أن تعتقد بطلان عبادة غير الله، وتتركها، وتبغضها، وتكفّر أهلها، وتعاديهم»",
            meal: "«Allah'tan başkasına yapılan ibadetin bâtıl olduğuna inanman, onu terk etmen, ondan buğz etmen, ehlini tekfir etmen ve onlara düşmanlık etmendir.»",
            ref: "Şeyh Muhammed b. Abdülvehhab (rahimehullah), «Ma‘ne’t-Tâğût ve Ruûsu Envâih» risalesi",
            body: "Önceki derste birincisini, yani kalbin ameli olan <button type=\"button\" class=\"gl\" data-k=\"itikad\" aria-expanded=\"false\">itikadı</button> işledik. Bu derste ikincisini ele alıyoruz: onun amelde görünen sonucu olan terk." },
          children: [
            { id: "b1a1", label: "1 · İtikad ← önceki ders" },
            { id: "b1a2", label: "2 · Terk ← dersimiz", hot: true },
            { id: "b1a3", label: "3 · Buğz" },
            { id: "b1a4", label: "4 · Tekfir" },
            { id: "b1a5", label: "5 · Düşmanlık" }
          ] },
        { id: "b1b", label: "Dersin amacı",
          card: { tag: "Dersin amacı", title: "Hayatta görünen bir kavrayış",
            body: "Öğrencinin «<button type=\"button\" class=\"gl\" data-k=\"tagut\" aria-expanded=\"false\">tâğuta</button> ibadeti terk etmek» ifadesini sadece ezberlemesi değil; anlamını kavraması, bu esasın hayatında nasıl görüneceğini ve Allah'tan başkasına yöneltilen hangi ibadetleri terk edeceğini bilmesidir." } }
      ]
    },
    {
      id: "b2", label: "Terkin Anlamı",
      children: [
        { id: "b2a", label: "Sözlükte: «terk»",
          card: { tag: "Terkin sözlük anlamı", big: "تَرَكَ",
            ar: "﴿إِنِّي تَرَكْتُ مِلَّةَ قَوْمٍ لَا يُؤْمِنُونَ بِاللَّهِ﴾", meal: "«Ben, Allah'a inanmayan bir kavmin dinini terk ettim.»", ref: "Yûsuf, 37",
            body: "Terk: bir şeyi bırakmak, ondan yüz çevirmek ve ona devam etmemektir." },
          children: [
            { id: "b2a1", label: "Yemeği terk etti: ondan uzak durdu" },
            { id: "b2a2", label: "İşi terk etti: işi bıraktı" },
            { id: "b2a3", label: "Bir şeyi terk etti: artık yapmaz oldu" }
          ] },
        { id: "b2b", label: "İctinab: Kur'an'ın lafzı", hot: true,
          card: { tag: "Terk ve ictinab", title: "İctinab, terkten daha kapsamlıdır",
            ar: "﴿وَاجْتَنِبُوا الطَّاغُوتَ﴾", meal: "«Tâğuttan kaçının.»", ref: "Nahl, 36",
            body: "«Cânib» kökündendir: senin bir yanda, o şeyin başka bir yanda olması. Fiili bırakmayı ve onun vasıtalarından, mekânlarından uzak durmayı içerir." } },
        { id: "b2c", label: "Terim olarak",
          card: { tag: "Bu dersteki anlamıyla terk", title: "Tanım",
            quote: "Müslümanın Allah'tan başkasına hiçbir ibadeti yöneltmemesi; onu yapmaması, ona devam etmemesi ve onunla hiçbir mahlûka yaklaşmamasıdır.",
            body: "Buradaki terk sadece kalpteki bir düşünce değildir; amelde görünen bir eseri vardır." },
          children: [
            { id: "b2c1", label: "Kesintisiz bir terk",
              card: { tag: "Uyarı", title: "İstenen terk kalıcıdır",
                body: "Sözlükte terk, bağlama göre geçici de kalıcı da olabilir. Bu konuda istenen terk ise kalıcıdır; Müslüman Allah'tan başkasına ibadeti bir süre bırakıp sonra ona dönmez." } },
            { id: "b2c2", label: "Sevap kazandıran bir amel",
              card: { tag: "Not", title: "Terk, kastedilen bir ibadettir",
                body: "Müslüman, Allah'ın emrine uymak niyetiyle terk ettiğinde sevap kazanır; fiilin hayatında hiç bulunmaması ya da aklına gelmemesi bu değildir." } }
          ] }
      ]
    },
    {
      id: "b3", label: "Terkin Hakikati",
      children: [
        { id: "b3a", label: "Tâğuta ibadetten maksat",
          card: { tag: "İmam İbnü'l-Kayyim'in (rahimehullah) tanımı",
            ar: "«الطاغوت ما تجاوز به العبد حدّه من معبود أو متبوع أو مطاع»",
            meal: "«Tâğut, kulun kendisiyle haddini aştığı mabud, metbû ya da mutâ'dır.»",
            body: "<button type=\"button\" class=\"gl\" data-k=\"tugyan\" aria-expanded=\"false\">Tuğyandan</button>, yani haddi aşmaktan türemiştir. Dersimizde kastedilen ibadet yönüdür: Allah'tan başkasına yöneltilen ibadet; biz onu terk ederiz." } },
        { id: "b3b", label: "Kapsamlı tanım", hot: true,
          card: { tag: "Tâğuta ibadeti terkin hakikati",
            quote: "Müslümanın Allah'tan başkasına hiçbir ibadet türünü kalbiyle, diliyle ve azalarıyla yöneltmemesi, ona götüren şeylerden kaçınması, bunu Allah'ın emrine uymak için yapması ve insanlar muhalefet etse de bunda sebat etmesidir.",
            body: "İbadet edilen ister nebi, ister melek, ister veli ya da başka biri olsun. Bu terk, Müslümanın nerede olursa olsun hayatındaki sabit bir esastır." } },
        { id: "b3c", label: "Terkin dört şekli",
          children: [
            { id: "b3c1", label: "İbadeti başkasına yöneltmemek",
              card: { tag: "Birinci şekil", title: "İbadeti Allah'tan başkasına yöneltmemek",
                body: "Allah'tan başkasına ibadet duası etmez; O'ndan başkası için kurban kesmez, adak adamaz, secde etmez, tavaf etmez; yalnız Allah'ın gücü yettiği şeylerde ölüden ya da <button type=\"button\" class=\"gl\" data-k=\"gaip\" aria-expanded=\"false\">gaipten</button> <button type=\"button\" class=\"gl\" data-k=\"medet\" aria-expanded=\"false\">medet</button> istemez." } },
            { id: "b3c2", label: "Ehliyle birlikte katılmamak",
              card: { tag: "İkinci şekil", title: "Ehliyle birlikte katılmayı terk",
                body: "Bizzat yapmasa bile, Allah'tan başkasına ibadet edilen törenlerde katılarak ya da onaylayarak bulunmaz." } },
            { id: "b3c3", label: "Vasıtalarından kaçınmak",
              card: { tag: "Üçüncü şekil", title: "Vasıtalardan ve sebeplerden kaçınmak",
                body: "Salihler hakkında aşırılık ve Allah'tan başkasına ibadet edilen yerlerde ibadet gibi." } },
            { id: "b3c4", label: "Terkte sebat",
              card: { tag: "Dördüncü şekil", title: "Terkte sebat",
                body: "Hatır için, utanarak ya da âdet ve çevrenin etkisiyle ona geri dönmez." } }
          ] },
        { id: "b3d", label: "Terkin alanları",
          children: [
            { id: "b3d1", label: "Kalp: ibadet kastıyla başkasına yönelmez" },
            { id: "b3d2", label: "Dil: Allah'tan başkasına dua etmez" },
            { id: "b3d3", label: "Azalar: başkası için kurban, secde, tavaf yok" }
          ] },
        { id: "b3e", label: "Tek bir şekli terk değildir",
          card: { tag: "Uyarı", title: "Putlarla sınırlı değildir",
            body: "<button type=\"button\" class=\"gl\" data-k=\"tagut\" aria-expanded=\"false\">Tâğuta</button> ibadeti putlara secdeyle sınırlamak yanlıştır; terk, Allah'tan başkasına yöneltilen ibadetin bütün şekillerini kapsar: dua, kurban, adak, secde ve kalbî ibadetler." } }
      ]
    },
    {
      id: "b4", label: "İtikad ve Terk",
      children: [
        { id: "b4a", label: "İtikadsız terk: yetmez",
          card: { tag: "Birinci durum", title: "İtikadsız terk",
            body: "Allah'tan başkasına ibadet edilmeyen bir ortamda büyüdüğü için yapmadı, ama yapılmasında sakınca görmez ve «Herkesin yolu kendine» der. Bu terk ibadet terki değil âdet terkidir; ortamı değişince kaybolabilir." } },
        { id: "b4b", label: "Terksiz itikad: çelişki",
          card: { tag: "İkinci durum", title: "Terksiz itikad",
            body: "«Allah'tan başkasına kurban kesmenin <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıl</button> olduğunu biliyorum» der, sonra ailesinin hatırı ya da mevkii için kendi isteğiyle keser. Fiili sözünü bozar; çünkü kesin <button type=\"button\" class=\"gl\" data-k=\"itikad\" aria-expanded=\"false\">itikad</button>, gereğiyle amel etmeyi gerektirir." } },
        { id: "b4c", label: "İtikad ve terk: istenen", hot: true,
          card: { tag: "Üçüncü durum", title: "Muvahhidin hâli",
            body: "Kalbi, Allah'tan başkasına ibadetin <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıllığına</button> kesin inanır; onu Allah'a kulluk niyetiyle terk eder ve ondan kaçınır; kavmine muhalif olsa da sebat eder, İbrahim (a.s.) ve Ashâb-ı Kehf gibi." } },
        { id: "b4d", label: "Doktor örneği",
          card: { tag: "Örnek", title: "Doğru itikad davranışta görünür",
            body: "Bir yiyeceğin zehirli olduğunu kesin bilen bir doktor onu isteyerek yerse, zararına inandığını söylediğinde kimse onu tasdik etmez." } },
        { id: "b4e", label: "Görünürde terk yeterli mi?",
          children: [
            { id: "b4e1", label: "Çevre sebebiyle terk",
              card: { tag: "Görünürdeki terk · 1", title: "Çevre sebebiyle terk",
                body: "Kabirlere ibadetin olmadığı bir toplumda yaşadığı için hayatı boyunca katılmadı; bu terk <button type=\"button\" class=\"gl\" data-k=\"itikad\" aria-expanded=\"false\">itikad</button> değil âdet olabilir." } },
            { id: "b4e2", label: "Acizlik sebebiyle terk",
              card: { tag: "Görünürdeki terk · 2", title: "Acizlik sebebiyle terk",
                body: "Memleketinin tazim ettiği bir kabrin yanında kurban kesmeyi kalben ister, ama oraya gitme imkânı bulamaz. Bu kişi onu yapmasa da hakikatte o ibadeti terk etmiş değildir; çünkü kalbi hâlâ ona bağlıdır." } },
            { id: "b4e3", label: "İnsanlardan korkarak terk",
              card: { tag: "Görünürdeki terk · 3", title: "İnsanlardan korkarak terk",
                body: "İnsanlardan ya da cezadan korktuğu için uzak durur, fiilin <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıllığına</button> ise inanmaz. İstenen terk, dışarıdan bir sebebin dayattığı değil, tevhid esasından doğan terktir." } }
          ] }
      ]
    },
    {
      id: "b5", label: "İbadet ve Ölçüleri",
      children: [
        { id: "b5a", label: "İbadet çeşitleri",
          children: [
            { id: "b5a1", label: "Dua",
              card: { tag: "İbadet çeşitleri · 1", title: "Dua",
                ar: "﴿وَقَالَ رَبُّكُمُ ادْعُونِي أَسْتَجِبْ لَكُمْ﴾", meal: "«Rabbiniz dedi ki: Bana dua edin, size icabet edeyim.»", ref: "Ğâfir, 60",
                body: "İbadetlerin en büyüklerindendir; Müslüman hiçbir mahlûka ibadet duası etmez ve ancak Allah'a yöneltilebilecek şeyle ona yönelmez." } },
            { id: "b5a2", label: "Kurban",
              card: { tag: "İbadet çeşitleri · 2", title: "Kurban",
                ar: "﴿فَصَلِّ لِرَبِّكَ وَانْحَرْ﴾", meal: "«Rabbin için namaz kıl ve kurban kes.»", ref: "Kevser, 2",
                body: "Yemek için kesmek olağan bir fiildir; yaklaşma kastıyla kesmek ise ibadettir ve yalnız Allah içindir." } },
            { id: "b5a3", label: "Adak",
              card: { tag: "İbadet çeşitleri · 3", title: "Adak",
                ar: "﴿يُوفُونَ بِالنَّذْرِ﴾", meal: "«Onlar adaklarını yerine getirirler.»", ref: "İnsan, 7",
                body: "Adak bir ibadettir; Allah'tan başkasına adanmaz." } },
            { id: "b5a4", label: "Secde",
              card: { tag: "İbadet çeşitleri · 4", title: "Secde",
                body: "Makamı ya da salihliği ne kadar yüksek olursa olsun hiçbir mahlûka ibadet secdesi edilmez." } },
            { id: "b5a5", label: "Kalbî ibadetler",
              card: { tag: "İbadet çeşitleri · 5", title: "Tevekkül, korku, ümit ve inabe",
                ar: "﴿وَعَلَى اللَّهِ فَتَوَكَّلُوا إِنْ كُنْتُمْ مُؤْمِنِينَ﴾", meal: "«Eğer müminseniz yalnız Allah'a tevekkül edin.»", ref: "Mâide, 23",
                body: "Her korku, ümit veya tevekkül ibadet değildir; kastedilen ibadet türünden olanıdır ve o yalnız Allah'a yöneltilir." } }
          ] },
        { id: "b5b", label: "İbadet olmayanlar",
          card: { tag: "Önemli bir ölçü", title: "Mahlûka yöneltilen her fiil ibadet değildir",
            body: "Bunun ölçüsü zevk ve beğeni değil, delil ve ilim ehlinin sözüdür. Öğrenci, mahlûka saygı göstermek ile ona ibadet etmeyi birbirinden ayırmalıdır." },
          children: [
            { id: "b5b1", label: "Gücü yeten hazır diriden yardım istemek" },
            { id: "b5b2", label: "Açık tehlikeden tabii korku" },
            { id: "b5b3", label: "Anne-baba, evlat ve salihlere sevgi" },
            { id: "b5b4", label: "Âlimlere saygı ve onlara dua" },
            { id: "b5b5", label: "İbret ve ölüye dua için kabir ziyareti" }
          ] }
      ]
    },
    {
      id: "b6", label: "Şer'î Deliller",
      children: [
        { id: "b6a", label: "1. delil · Nahl, 36",
          card: { tag: "Birinci delil",
            ar: "﴿وَلَقَدْ بَعَثْنَا فِي كُلِّ أُمَّةٍ رَسُولًا أَنِ اعْبُدُوا اللَّهَ وَاجْتَنِبُوا الطَّاغُوتَ﴾",
            meal: "«Andolsun ki her ümmete: Allah'a ibadet edin ve tâğuttan kaçının, diye bir peygamber gönderdik.»", ref: "Nahl, 36",
            body: "Delil yönü: Bütün peygamberlerin daveti iki esasa dayanır: yalnız Allah'a ibadet ve <button type=\"button\" class=\"gl\" data-k=\"tagut\" aria-expanded=\"false\">tâğuttan</button> kaçınmak. Kaçınma emri, terk emrinden daha kapsamlıdır." } },
        { id: "b6b", label: "2. delil · Zümer, 17", hot: true,
          card: { tag: "İkinci delil · Bu konudaki en açık ayet",
            ar: "﴿وَالَّذِينَ اجْتَنَبُوا الطَّاغُوتَ أَنْ يَعْبُدُوهَا وَأَنَابُوا إِلَى اللَّهِ لَهُمُ الْبُشْرَىٰ فَبَشِّرْ عِبَادِ﴾",
            meal: "«Tâğuta ibadet etmekten kaçınıp Allah'a yönelenlere müjde vardır. Kullarımı müjdele.»", ref: "Zümer, 17",
            body: "Delil yönü: Kaçınmanın ona ibadetten kaçınmak olduğunu açıkça belirtir; terki Allah'a yönelmeyle birlikte zikreder, böylece <button type=\"button\" class=\"gl\" data-k=\"nefy\" aria-expanded=\"false\">nefy</button> ve <button type=\"button\" class=\"gl\" data-k=\"isbat\" aria-expanded=\"false\">isbat</button> bir araya gelir ve bunu yapanlara müjde verilir." } },
        { id: "b6c", label: "3. delil · Bakara, 256",
          card: { tag: "Üçüncü delil",
            ar: "﴿فَمَنْ يَكْفُرْ بِالطَّاغُوتِ وَيُؤْمِنْ بِاللَّهِ فَقَدِ اسْتَمْسَكَ بِالْعُرْوَةِ الْوُثْقَى﴾",
            meal: "«Kim tâğutu inkâr edip Allah'a iman ederse, kopmayan sağlam bir kulpa yapışmıştır.»", ref: "Bakara, 256",
            body: "Delil yönü: <button type=\"button\" class=\"gl\" data-k=\"tagut\" aria-expanded=\"false\">Tâğutu</button> inkârın gereği ona ibadeti terk etmek; Allah'a imanın gereği ise O'nu ibadette birlemektir." } },
        { id: "b6d", label: "4. delil · Cin, 18",
          card: { tag: "Dördüncü delil",
            ar: "﴿وَأَنَّ الْمَسَاجِدَ لِلَّهِ فَلَا تَدْعُوا مَعَ اللَّهِ أَحَدًا﴾",
            meal: "«Mescitler şüphesiz Allah'ındır. O halde Allah ile birlikte kimseye dua etmeyin.»", ref: "Cin, 18",
            body: "Delil yönü: Allah, kendisiyle birlikte kimseye dua edilmesini yasakladı; dua ibadetlerin en büyüklerindendir, öyleyse Allah'tan başkasına ibadet duası terk edilmelidir." } },
        { id: "b6e", label: "5. delil · En'âm, 162",
          card: { tag: "Beşinci delil",
            ar: "﴿قُلْ إِنَّ صَلَاتِي وَنُسُكِي وَمَحْيَايَ وَمَمَاتِي لِلَّهِ رَبِّ الْعَالَمِينَ ۝ لَا شَرِيكَ لَهُ﴾",
            meal: "«De ki: Namazım, kurbanım, hayatım ve ölümüm âlemlerin Rabbi Allah içindir. O'nun ortağı yoktur.»", ref: "En'âm, 162–163",
            body: "Delil yönü: Nüsük, ibadet olarak kesilen kurbanı kapsar; Allah onu yalnız kendisine has kılmıştır. Müslüman ibadetini Allah ile bir mahlûk arasında ortak kılmaz." } },
        { id: "b6f", label: "6. delil · Kâfirûn",
          card: { tag: "Altıncı delil",
            ar: "﴿قُلْ يَا أَيُّهَا الْكَافِرُونَ ۝ لَا أَعْبُدُ مَا تَعْبُدُونَ﴾",
            meal: "«De ki: Ey kâfirler! Ben sizin ibadet ettiklerinize ibadet etmem.»", ref: "Kâfirûn, 1–2",
            body: "Delil yönü: Peygamber (s.a.v.) onların ibadet ettiklerini şimdi de gelecekte de kesin olarak terk ettiğini ilan etti; terk pazarlık ve nöbetleşme kabul etmez." } },
        { id: "b6g", label: "7. delil · İbrahim'in uzaklaşması",
          card: { tag: "Yedinci delil",
            ar: "﴿وَأَعْتَزِلُكُمْ وَمَا تَدْعُونَ مِنْ دُونِ اللَّهِ وَأَدْعُو رَبِّي عَسَىٰ أَلَّا أَكُونَ بِدُعَاءِ رَبِّي شَقِيًّا﴾",
            meal: "«Sizden ve Allah'ı bırakıp yalvardıklarınızdan uzaklaşıyorum; Rabbime dua ediyorum. Umarım Rabbime duam sebebiyle bedbaht olmam.»", ref: "Meryem, 48",
            body: "Delil yönü: Onların taptıklarını bıraktı ve Rabbine yöneldi; Allah da ona karşılık verdi: «Onlardan ve Allah'ı bırakıp ibadet ettiklerinden uzaklaşınca, ona İshak'ı ve Yakub'u bağışladık» (Meryem, 49)." } },
        { id: "b6h", label: "8. delil · Ashâb-ı Kehf",
          card: { tag: "Sekizinci delil",
            ar: "﴿وَإِذِ اعْتَزَلْتُمُوهُمْ وَمَا يَعْبُدُونَ إِلَّا اللَّهَ فَأْوُوا إِلَى الْكَهْفِ﴾",
            meal: "«Onlardan ve Allah dışında taptıklarından uzaklaştığınıza göre mağaraya sığının.»", ref: "Kehf, 16",
            body: "Delil yönü: Kavimlerinin taptıklarını terk edip yalnız Allah'ı istisna ettiler ve azınlıkta olmalarına rağmen sebat ettiler; terkte sebatın ve muhaliflerin çokluğuna aldanmamanın amelî örneğidir." } },
        { id: "b6i", label: "9. delil · Târık hadisi",
          card: { tag: "Dokuzuncu delil · Müslim rivayet etmiştir",
            ar: "«مَنْ قَالَ: لَا إِلَهَ إِلَّا اللَّهُ، وَكَفَرَ بِمَا يُعْبَدُ مِنْ دُونِ اللَّهِ، حَرُمَ مَالُهُ وَدَمُهُ، وَحِسَابُهُ عَلَى اللَّهِ»",
            meal: "«Kim Lâ ilâhe illallah der ve Allah'tan başka ibadet edilen şeyleri inkâr ederse, malı ve kanı haram olur; hesabı da Allah'a kalmıştır.»", ref: "Târık b. Eşyem el-Eşcaî (r.a.)",
            body: "Delil yönü: Peygamber (s.a.v.) tevhid kelimesini, Allah'tan başka ibadet edilenleri inkârla birlikte zikretti; bunun en açık gereklerinden biri Allah'tan başkasına ibadeti terk etmektir." } },
        { id: "b6j", label: "10. delil · Buvâne hadisi",
          card: { tag: "Onuncu delil · Ebû Dâvûd ve Beyhakî rivayet etmiştir",
            ar: "«هَلْ كَانَ فِيهَا وَثَنٌ مِنْ أَوْثَانِ الْجَاهِلِيَّةِ يُعْبَدُ؟» ... «فَهَلْ كَانَ فِيهَا عِيدٌ مِنْ أَعْيَادِهِمْ؟»",
            meal: "Buvâne'de deve kesmeyi adayan adama: «Orada cahiliye putlarından ibadet edilen bir put var mıydı?» «Hayır.» «Peki orada onların bayramlarından biri yapılıyor muydu?» «Hayır.» Bunun üzerine adağını yerine getirmesine izin verdi.",
            ref: "Sâbit b. Dahhâk (r.a.)",
            body: "Delil yönü: Peygamber (s.a.v.), orasının put ibadeti ya da onların bayramı yeri olmadığından emin olana kadar Allah için kurban kesmeye izin vermedi; bu, Allah'tan başkasına ibadet edilen yerlerden ve vasıtalardan kaçınmada bir asıldır." } }
      ]
    },
    {
      id: "b7", label: "Uygulamalı Meseleler",
      children: [
        { id: "b7a", label: "Tevhid kelimesi",
          card: { tag: "Lâ ilâhe illallah", title: "Hak olarak ibadet edilen yalnız Allah'tır",
            body: "Kelimenin kalpte de amelde de bir gereği vardır. «Lâ ilâhe illallah» deyip sonra ibadeti Allah'tan başkasına yönelten, diliyle <button type=\"button\" class=\"gl\" data-k=\"isbat\" aria-expanded=\"false\">isbat</button> ettiğini ameliyle bozmuştur." },
          children: [
            { id: "b7a1", label: "Lâ ilâhe ← nefy ← başkasına ibadeti terk", hot: true },
            { id: "b7a2", label: "illallah ← isbat ← ibadette Allah'ı birlemek" }
          ] },
        { id: "b7b", label: "İbadeti terk ve kişiler hakkında hüküm",
          card: { tag: "Meseleleri karıştırmamak", title: "Ondan beri olan da ibadet edilebilir",
            ar: "﴿مَا قُلْتُ لَهُمْ إِلَّا مَا أَمَرْتَنِي بِهِ أَنِ اعْبُدُوا اللَّهَ رَبِّي وَرَبَّكُمْ﴾",
            meal: "«Ben onlara sadece bana emrettiğin şeyi söyledim: Rabbim ve Rabbiniz olan Allah'a ibadet edin.»", ref: "Mâide, 117",
            body: "Îsâ (a.s.) kerim bir nebidir; Allah'ı bırakıp ona ibadet etmek <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıldır</button>, ama o kendisine ibadet edenlerden <button type=\"button\" class=\"gl\" data-k=\"beri\" aria-expanded=\"false\">beridir</button>." },
          children: [
            { id: "b7b1", label: "Allah'tan başkasına ibadeti terk" },
            { id: "b7b2", label: "İbadetin bâtıl olduğu hükmü" },
            { id: "b7b3", label: "Belirli kişi hakkında hüküm",
              card: { tag: "Meseleleri karıştırmamak", title: "Belirli kişiler hakkında hüküm",
                body: "İlim ehlinin belirlediği şartları, engelleri ve ölçüleri vardır; sadece <button type=\"button\" class=\"gl\" data-k=\"tagut\" aria-expanded=\"false\">tâğuta</button> ibadeti terkin anlamını öğrenmekten çıkarılmaz." } }
          ] },
        { id: "b7c", label: "Uygulamalı örnekler",
          children: [
            { id: "b7c1", label: "Sıkıntıda yalnız Allah'a sığınır",
              card: { tag: "Örnek", title: "Sıkıntıda dua",
                ar: "﴿أَمَّنْ يُجِيبُ الْمُضْطَرَّ إِذَا دَعَاهُ وَيَكْشِفُ السُّوءَ﴾", meal: "«Darda kalan kimse kendisine dua ettiğinde ona icabet eden ve sıkıntıyı gideren kimdir?»", ref: "Neml, 62",
                body: "Bir sıkıntıya uğradığında yalnız Allah'a sığınır; bazı insanların alıştığı gibi ölülerden <button type=\"button\" class=\"gl\" data-k=\"medet\" aria-expanded=\"false\">medet</button> ummayı terk eder." } },
            { id: "b7c2", label: "Kabir sahibine kurbana katılmaz" },
            { id: "b7c3", label: "Başkasına ibadet edilen törende bulunmaz" },
            { id: "b7c4", label: "Kalbi başkasına bağlanmaz, Allah'a tevekkül eder" },
            { id: "b7c5", label: "Miras kalan âdetteki şirki terk eder" }
          ] },
        { id: "b7d", label: "Dikkat edilecek hatalar",
          children: [
            { id: "b7d1", label: "Tâğutu putlarla sınırlamak" },
            { id: "b7d2", label: "Mahlûktan her talebi ibadet saymak" },
            { id: "b7d3", label: "Terkin itikada gerek bırakmadığını sanmak" },
            { id: "b7d4", label: "Kişiler hakkında hükümde aşırı gitmek" },
            { id: "b7d5", label: "Terki çevreye bağlamak" },
            { id: "b7d7", label: "Zorlanan kişinin (mükreh) durumu",
              card: { tag: "Uyarı", title: "Zorlanan kişinin durumu",
                ar: "﴿إِلَّا مَنْ أُكْرِهَ وَقَلْبُهُ مُطْمَئِنٌّ بِالْإِيمَانِ﴾", meal: "«Kalbi imanla dolu olduğu halde zorlanan hariç.»", ref: "Nahl, 106",
                body: "İkrahın ilim ehlinin açıkladığı şartları ve ölçüleri vardır; hatır, utanma ve mevki kaygısı ikrah sayılmaz." } }
          ] },
        { id: "b7e", label: "Faydaları",
          children: [
            { id: "b7e1", label: "Allah'tan müjde" },
            { id: "b7e2", label: "Hayırlı karşılık" },
            { id: "b7e3", label: "Hidayet ve rahmet" },
            { id: "b7e4", label: "Tevhidin sadakati" },
            { id: "b7e5", label: "Kalbin özgürlüğü" }
          ] }
      ]
    }
  ],
  jamia: "Tâğuta ibadeti terk etmek; Müslümanın Allah'tan başkasına hiçbir ibadet türünü yöneltmemesi, yani ancak Allah'a yapılabilecek duayı, kurbanı, adağı, secdeyi ve diğer ibadetleri başkasına yöneltmeyi terk etmesi, bunlara götüren şeylerden kaçınması, ibadette yalnız Allah'ı birlemesi ve insanlar muhalefet etse de bunda sebat etmesidir. Bu terk, Allah'tan başkasına ibadetin bâtıllığına itikadın ve «Lâ ilâhe illallah» kelimesinin gereklerindendir.",
  closing: "Allah Teâlâ'dan bize faydalı ilim, salih amel ve ihlas nasip etmesini, bizi yalnız O'na ibadet edenlerden kılmasını ve tevhid üzere sabit kılmasını dileriz.",
  ui: window.LESSON.ui,
  quiz: [
    { q: "Terk ile ictinab arasındaki fark nedir?",
      o: ["Aralarında fark yoktur", "İctinab daha kapsamlıdır: fiili bırakmak ve vasıtalarından uzak durmak", "Terk, ictinabdan daha kapsamlıdır", "İctinab yalnız kalple ilgilidir"], a: 1,
      x: "İctinab «cânib» kökündendir: senin bir yanda, o şeyin başka bir yanda olması; fiili bırakmayı ve vasıtalarından, mekânlarından uzak durmayı içerir." },
    { q: "Tâğuta ibadeti terk konusundaki en açık ayet hangisidir?",
      o: ["«Tâğuta ibadet etmekten kaçınanlar…» (Zümer, 17)", "«Rabbin için namaz kıl ve kurban kes» (Kevser, 2)", "«Adaklarını yerine getirirler» (İnsan, 7)", "«Bana dua edin» (Ğâfir, 60)"], a: 0,
      x: "Zümer ayeti, kaçınmanın ona ibadetten kaçınmak olduğunu açıkça belirtir ve bunu Allah'a yönelmeyle birlikte zikreder." },
    { q: "Allah'tan başkasına kurban kesmenin bâtıl olduğuna inandığını söyleyip ailesinin hatırı için kesen kişinin durumu nedir?",
      o: ["Hatır için yaptığından mazurdur", "Bâtıllığına inandığı sürece durumu doğrudur", "Fiili, iddia ettiği itikadla çelişir", "Bu bir ikrahtır"], a: 2,
      x: "Kesin itikad, gereğiyle amel etmeyi gerektirir; hatır, mazeret sayılan bir ikrah değildir." },
    { q: "Kavminin tazim ettiği bir kabrin yanında kurban kesmeyi isteyen, ama yolculuk imkânı bulamayan kişi ibadeti terk etmiş midir?",
      o: ["Evet, çünkü yapmadı", "Hayır; kalbi hâlâ ona bağlıdır", "Evet, uzun süre geçerse", "Kalbe hiç bakılmaz"], a: 1,
      x: "Acizlik sebebiyle terk, tek başına gerçek terki göstermez; istenen terk tevhid esasından doğan terktir." },
    { q: "Aşağıdakilerden hangisi aslında ibadet değildir?",
      o: ["Kabir sahibine yaklaşmak için kurban kesmek", "Ölüye dua edip ondan medet ummak", "Gücü yeten hazır diriden, gücü yettiği şeyde yardım istemek", "Bir mahlûka ibadet secdesi etmek"], a: 2,
      x: "Gücü yeten hazır diriden yardım istemek olağan bir fiildir; ibadete has olan ise ancak Allah'a yöneltilir." },
    { q: "Buvâne'de adak hadisinin delil yönü nedir?",
      o: ["Her yerde kurban kesmenin caizliği", "Allah'tan başkasına ibadet edilen yerlerden ve vasıtalardan kaçınmak", "Adağın mutlak olarak haram oluşu", "Bütün bayramların mubah oluşu"], a: 1,
      x: "Peygamber (s.a.v.), orasının put ibadeti ya da onların bayramı yeri olmadığından emin olana kadar Allah için kurban kesmeye izin vermedi." },
    { q: "Bu konuda istenen terk geçici midir, kalıcı mı?",
      o: ["Kesintisiz ve kalıcıdır", "İhtiyaca göre geçicidir", "Bir ülkede olur, başka bir ülkede olmaz", "Yalnızca âlimler yanındayken geçerlidir"], a: 0,
      x: "Sözlükte terk geçici de kalıcı da olabilir; burada istenen terk ise kalıcıdır. Müslüman Allah'tan başkasına ibadeti bir süre bırakıp sonra ona dönmez." },
    { q: "Tâğuta ibadeti terkin alanları nelerdir?",
      o: ["Yalnızca azalar", "Yalnızca dil", "Kalp, dil ve azalar", "Yalnızca kalp"], a: 2,
      x: "Kalp: ibadet kastıyla başkasına yönelmez; dil: Allah'tan başkasına dua etmez; azalar: başkası için kurban kesmez, secde etmez." },
    { q: "Allah'tan başkasına ibadet edilmeyen bir ortamda büyüdüğü için yapmamış, ama «Herkesin yolu kendine» diyen kişinin terki nasıl nitelenir?",
      o: ["Övülen tam bir terk", "İbadet terki değil, âdet terki", "Terksiz itikad", "İkrah sebebiyle terk"], a: 1,
      x: "Bu, itikadsız terktir; ibadet terki değil âdet terkidir ve ortamı değişince kaybolabilir." },
    { q: "Müslüman, Allah'tan başkasına ibadeti terk etmesinden ne zaman sevap kazanır?",
      o: ["Terkiyle Allah'ın emrine uymayı kastettiğinde", "Kazanmaz; çünkü terk bir amel değildir", "Aklına hiç gelmese de kazanır", "Yalnızca terkini insanlara ilan ettiğinde"], a: 0,
      x: "Terk, kastedilen bir ibadettir; Müslüman onunla Allah'ın emrine uymayı kastettiğinde sevap kazanır, fiilin hayatında hiç bulunmaması bu değildir." },
    { q: "Kâfirûn suresi terk konusunda neyi gösterir?",
      o: ["İbadette nöbetleşmenin caizliğini", "Terkin şimdi olup gelecekte olmadığını", "Yalnızca Kureyş'e has olduğunu", "Terkin pazarlık ve nöbetleşme kabul etmeyen kesin bir terk olduğunu"], a: 3,
      x: "«Ben sizin ibadet ettiklerinize ibadet etmem»: Peygamber (s.a.v.) onların ibadet ettiklerini şimdi de gelecekte de kesin olarak terk ettiğini ilan etti." },
    { q: "Hatır, utanma ve mevki kaygısı muteber ikrahtan sayılır mı?",
      o: ["Evet, mutlak olarak", "Hayır; ikrahın bunları kapsamayan şartları ve ölçüleri vardır", "Evet, aile yanındaysa", "Evet, mevkiinden korkuyorsa"], a: 1,
      x: "«Kalbi imanla dolu olduğu halde zorlanan hariç» (Nahl, 106); ikrahın ilim ehlinin açıkladığı şartları vardır, hatır, utanma ve mevki kaygısı ikrah sayılmaz." },
    { q: "İbrahim aleyhisselam kavminden ve onların taptıklarından uzaklaşınca Allah ona karşılık olarak ne verdi?",
      o: ["Mülk ve saltanat", "Çok mal", "Kavmine karşı bir savaşta zafer", "Ona İshak'ı ve Yakub'u bağışladı"], a: 3,
      x: "«Onlardan ve Allah'ı bırakıp ibadet ettiklerinden uzaklaşınca, ona İshak'ı ve Yakub'u bağışladık» (Meryem, 49)." }
  ]
};
window.LESSON2.n=2;window.LESSON2.series="taghut";
window.LESSONS=[window.LESSON2];
