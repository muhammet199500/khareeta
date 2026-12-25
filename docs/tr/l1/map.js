window.LESSON = {
  title: "Tâğuta İbadetin Bâtıl Olduğuna İtikad",
  root: { id: "root", label: "Tâğuta İbadetin\nBâtıl Olduğuna İtikad" },
  branches: [
    {
      id: "b1", label: "Dersin Esası",
      children: [
        { id: "b1a", label: "Şeyh Muhammed b. Abdülvehhab'ın sözü",
          card: { tag: "Dersin esası", title: "Tâğutu inkârın keyfiyeti",
            ar: "«أن تعتقد بطلان عبادة غير الله، وتتركها، وتبغضها، وتكفّر أهلها، وتعاديهم»",
            meal: "«Allah'tan başkasına yapılan ibadetin bâtıl olduğuna inanman, onu terk etmen, ondan buğz etmen, ehlini tekfir etmen ve onlara düşmanlık etmendir.»",
            ref: "Şeyh Muhammed b. Abdülvehhab (rahimehullah), «Ma‘ne’t-Tâğût ve Ruûsu Envâih» risalesi",
            body: "<button type=\"button\" class=\"gl\" data-k=\"tagut\" aria-expanded=\"false\">Tâğutu</button> inkârın <button type=\"button\" class=\"gl\" data-k=\"keyfiyet\" aria-expanded=\"false\">keyfiyetinde</button> beş husus vardır; bu derste yalnızca birincisini ele alıyoruz." },
          children: [
            { id: "b1a1", label: "1 · İtikad ← dersimiz", hot: true },
            { id: "b1a2", label: "2 · Terk" },
            { id: "b1a3", label: "3 · Buğz" },
            { id: "b1a4", label: "4 · Tekfir" },
            { id: "b1a5", label: "5 · Düşmanlık" }
          ] },
        { id: "b1b", label: "Dersin amacı",
          card: { tag: "Dersin amacı", title: "Kalpte yerleşen bir kavrayış",
            body: "Öğrencinin «Allah'tan başkasına yapılan ibadet <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıldır</button>» cümlesini sadece ezberlemesi değil; anlamını kavraması ve Allah'tan başkasına yöneltilen ibadete karşı kalbinde neyin yerleşmesi gerektiğini bilmesidir." } }
      ]
    },
    {
      id: "b2", label: "İtikadın Anlamı",
      children: [
        { id: "b2a", label: "Sözlükte: «akd» kökünden",
          card: { tag: "İtikadın sözlük anlamı", big: "عَقَدَ",
            body: "Akd, sözlükte bağlamak, sıkıca düğümlemek ve sağlamlaştırmak demektir. <button type=\"button\" class=\"gl\" data-k=\"itikad\" aria-expanded=\"false\">İtikad</button>, kalbin üzerine düğümlendiği ve yerleştiği bir anlamdır; gelip geçici bir düşünce değildir." },
          children: [
            { id: "b2a1", label: "İpi akdetti: bağladı, düğümledi" },
            { id: "b2a2", label: "Ahdi akdetti: yaptı, sağlamlaştırdı" },
            { id: "b2a3", label: "Kalbini akdetti: kesin inandı", hot: true }
          ] },
        { id: "b2b", label: "Terim olarak",
          card: { tag: "İtikadın terim anlamı", title: "Tanım",
            quote: "Bir şeye kesin olarak ve kalben tasdik ederek inanmak; öyle ki kalpte yerleşsin ve kalp ona mutmain olsun." },
          children: [
            { id: "b2b1", label: "Kesinlik",
              card: { tag: "Tanımın unsurları · 1", title: "Kesinlik (cezm)",
                body: "Kişinin bir meseledeki tavrını netleştirmesi, tereddütte kalmamasıdır. «İbadete yalnızca Allah mı layıktır?» diye sorulduğunda sağlam bir inançla «Evet» der. «Bilmiyorum» ya da «Belki» kesinlik değildir." } },
            { id: "b2b2", label: "Kalbî tasdik",
              card: { tag: "Tanımın unsurları · 2", title: "Kalbî tasdik",
                body: "Kalbin, inandığı anlamın doğruluğuna iman etmesidir. İnsan, âlimlerin Allah'tan başkasına ibadetin <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıl</button> olduğunu söylediğini bilip yine de bunu kalben tasdik etmeyebilir." } },
            { id: "b2b3", label: "Yerleşiklik",
              card: { tag: "Tanımın unsurları · 3", title: "Yerleşiklik (istikrar)",
                body: "<button type=\"button\" class=\"gl\" data-k=\"itikad\" aria-expanded=\"false\">İtikad</button>, birkaç an sonra kaybolan geçici düşünceden daha sağlamdır. Bu, öğrenmeye ve gözden geçirmeye engel değildir; kastedilen, inandığı sürece kesin olması ve tereddüt etmemesidir." } },
            { id: "b2b4", label: "Kalbin mutmain olması",
              card: { tag: "Tanımın unsurları · 4", title: "Kalbin mutmain olması (itminan)",
                body: "Kalbin tasdik ettiği şeye huzurla bağlanmasıdır. Müslüman sadece bir cümleyi ezberlemiş olmaz; kalbi, ibadete yalnızca Allah'ın layık olduğuna <button type=\"button\" class=\"gl\" data-k=\"mutmain\" aria-expanded=\"false\">mutmain</button> olur." } }
          ] }
      ]
    },
    {
      id: "b3", label: "Bilgi, Söz ve İtikad",
      children: [
        { id: "b3a", label: "Bilgi tek başına yetmez",
          children: [
            { id: "b3a1", label: "«Kalpleri kesin bildiği halde»",
              card: { tag: "Bilgi tek başına yetmez",
                ar: "﴿وَجَحَدُوا بِهَا وَاسْتَيْقَنَتْهَا أَنْفُسُهُمْ ظُلْمًا وَعُلُوًّا﴾",
                meal: "«Kalpleri onlara kesin olarak inandığı halde, zulüm ve büyüklenme yüzünden onları inkâr ettiler.»",
                ref: "Neml, 14",
                body: "Hakkı bildiler ve ondan emin oldular; buna rağmen zulüm ve kibir sebebiyle inkâr ettiler." } },
            { id: "b3a2", label: "«Oğullarını tanıdıkları gibi»",
              card: { tag: "Bilgi tek başına yetmez",
                ar: "﴿الَّذِينَ آتَيْنَاهُمُ الْكِتَابَ يَعْرِفُونَهُ كَمَا يَعْرِفُونَ أَبْنَاءَهُمْ﴾",
                meal: "«Kendilerine kitap verdiklerimiz onu, oğullarını tanıdıkları gibi tanırlar.»",
                ref: "Bakara, 146",
                body: "Zamir Peygamber ﷺ'e döner; onu ve <button type=\"button\" class=\"gl\" data-k=\"vasif\" aria-expanded=\"false\">vasıflarını</button> bildiklerini gösterir. Sadece bilmek, kalbî tasdik ve teslimiyetle karıştırılmamalıdır." } }
          ] },
        { id: "b3b", label: "Söz tek başına yetmez",
          children: [
            { id: "b3b1", label: "Münafıkların şahitliği",
              card: { tag: "Söz tek başına yetmez",
                ar: "﴿إِذَا جَاءَكَ الْمُنَافِقُونَ قَالُوا نَشْهَدُ إِنَّكَ لَرَسُولُ اللَّهِ وَاللَّهُ يَعْلَمُ إِنَّكَ لَرَسُولُهُ وَاللَّهُ يَشْهَدُ إِنَّ الْمُنَافِقِينَ لَكَاذِبُونَ﴾",
                meal: "«Münafıklar sana geldiklerinde: Şahitlik ederiz ki sen elbette Allah'ın Resulüsün, derler. Allah da bilir ki sen elbette O'nun Resulüsün. Allah şahitlik eder ki münafıklar kesinlikle yalancıdırlar.»",
                ref: "Münâfikûn, 1",
                body: "Sözleri kendi başına doğrudur; fakat Allah onları yalancı olarak nitelemiştir, çünkü kalplerinde sözlerine uygun bir tasdik yoktu." } },
            { id: "b3b2", label: "«Dilleriyle söylerler»",
              card: { tag: "Söz tek başına yetmez",
                ar: "﴿يَقُولُونَ بِأَلْسِنَتِهِمْ مَا لَيْسَ فِي قُلُوبِهِمْ﴾",
                meal: "«Kalplerinde olmayanı dilleriyle söylerler.»",
                ref: "Fetih, 11",
                body: "«Allah'tan başkasına ibadet <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıldır</button>» demek, kalpte <button type=\"button\" class=\"gl\" data-k=\"itikad\" aria-expanded=\"false\">itikadın</button> bulunduğu anlamına zorunlu olarak gelmez." } }
          ] },
        { id: "b3c", label: "Kesin itikad", hot: true,
          card: { tag: "Bu derste kastedilen mertebe", title: "Kesin itikad",
            ar: "﴿إِنَّمَا الْمُؤْمِنُونَ الَّذِينَ آمَنُوا بِاللَّهِ وَرَسُولِهِ ثُمَّ لَمْ يَرْتَابُوا﴾",
            meal: "«Müminler ancak Allah'a ve Resulüne iman eden, sonra hiç şüpheye düşmeyenlerdir.»",
            ref: "Hucurât, 15",
            body: "«Şüpheye düşmeyenler»: tereddüt etmeyenler. Gerçek iman, sadece bilgi ya da iddia değil; tasdik, yerleşiklik ve yakîndir." } }
      ]
    },
    {
      id: "b4", label: "İdrak Mertebeleri",
      children: [
        { id: "b4a", label: "Kesin itikad: tereddüt yok", hot: true,
          card: { tag: "İdrak mertebeleri · 1", title: "Kesin itikad",
            body: "Tereddüt içermeyen tasdiktir. Müslüman «Belki Allah'tan başkasına ibadet <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıldır</button>» ya da «Bence ağır basan, ibadete yalnızca Allah'ın layık olmasıdır» demez; ibadetin yalnızca Allah'ın hakkı olduğuna kesin olarak inanır." } },
        { id: "b4b", label: "Zan: ağır basan ihtimal",
          card: { tag: "İdrak mertebeleri · 2", title: "Zan",
            body: "Karşıt ihtimal devam etmekle birlikte iki ihtimalden birinin ağır basmasıdır. Örnek: Yerde ayak izleri gören kişi birinin geçtiğini zanneder; ama izler eski olabilir ya da başka bir sebepten kaynaklanabilir." } },
        { id: "b4c", label: "Şek: eşit iki ihtimal",
          card: { tag: "İdrak mertebeleri · 3", title: "Şek",
            body: "Birini diğerine tercih edemeden iki eşit ihtimal arasında kalmaktır. Örnek: Derse pazartesi mi yoksa salı mı katıldığını bilmemek." } },
        { id: "b4d", label: "Vehim: zayıf ihtimal",
          card: { tag: "İdrak mertebeleri · 4", title: "Vehim",
            body: "Karşıtından daha zayıf olan ihtimaldir. Örnek: Geçen arabanın arkadaşına ait olması ihtimali; daha güçlü ihtimal ise başkasına ait olmasıdır." } },
        { id: "b4e", label: "Zan hakkında iki uyarı",
          children: [
            { id: "b4e1", label: "Her zan kötü değildir",
              card: { tag: "Uyarı", title: "Her zan kötü değildir",
                body: "Muteber deliller ve karineler bulunduğunda, <button type=\"button\" class=\"gl\" data-k=\"fikih\" aria-expanded=\"false\">fıkhî</button> içtihat meselelerinin çoğunda ağır basan zanla amel edilir. Ancak iman ve tevhid esaslarında kesin tasdik şarttır." } },
            { id: "b4e2", label: "Zan, yakîn anlamında",
              card: { tag: "Uyarı", title: "Kur'an'da zan, yakîn anlamına gelebilir",
                ar: "﴿الَّذِينَ يَظُنُّونَ أَنَّهُمْ مُلَاقُو رَبِّهِمْ وَأَنَّهُمْ إِلَيْهِ رَاجِعُونَ﴾",
                meal: "«Onlar, Rablerine kavuşacaklarını ve O'na döneceklerini kesin olarak bilirler.»",
                ref: "Bakara, 46",
                body: "Burada «zannederler», yakînen bilirler demektir. Usul <button type=\"button\" class=\"gl\" data-k=\"istilah\" aria-expanded=\"false\">ıstılahı</button>, kelimenin Kur'an'da geçtiği her yere uygulanmaz." } }
          ] },
        { id: "b4f", label: "Her kesin inanç doğru mu? Hayır",
          card: { tag: "İnce bir mesele", title: "Her kesin itikad doğru mudur? Hayır",
            body: "<button type=\"button\" class=\"gl\" data-k=\"itikad\" aria-expanded=\"false\">İtikadın</button> kalpte bulunması bir şey, hakka uygun olması başka bir şeydir. Tevhidde istenen: kalpte kesinlik ve şeriata uygun bir içerik." } }
      ]
    },
    {
      id: "b5", label: "İtikadın Hakikati",
      children: [
        { id: "b5a", label: "Tanım",
          card: { tag: "Tâğuta ibadetin bâtıllığına itikadın hakikati",
            quote: "Müslümanın; Allah'tan başkasına yöneltilen her ibadetin bâtıl olduğuna, ibadete yalnızca Allah'ın layık olduğuna ve O'ndan başka ibadet edilen hiçbir şeyin ibadetten hiçbir paya layık olmadığına kesin olarak inanmasıdır.",
            body: "Şeyhin ifadesi «terk etmen» ile değil «inanman» ile başlar; çünkü önce kalbin neye inandığı kastedilir." } },
        { id: "b5b", label: "İbadete yalnızca Allah layıktır",
          card: { tag: "Birinci anlam",
            ar: "﴿ذَٰلِكُمُ اللَّهُ رَبُّكُمْ لَا إِلَٰهَ إِلَّا هُوَ خَالِقُ كُلِّ شَيْءٍ فَاعْبُدُوهُ وَهُوَ عَلَىٰ كُلِّ شَيْءٍ وَكِيلٌ﴾",
            meal: "«İşte Rabbiniz Allah budur. O'ndan başka ilah yoktur. Her şeyin yaratıcısıdır; öyleyse O'na ibadet edin. O, her şeye vekildir.»",
            ref: "En'âm, 102",
            body: "Allah rubûbiyetini ve her şeyi yarattığını zikretmiş, ardından kendisine ibadet edilmesini emretmiştir." } },
        { id: "b5c", label: "Allah'tan başkasına ibadet bâtıldır",
          card: { tag: "İkinci anlam",
            ar: "﴿ذَٰلِكَ بِأَنَّ اللَّهَ هُوَ الْحَقُّ وَأَنَّ مَا يَدْعُونَ مِنْ دُونِهِ هُوَ الْبَاطِلُ وَأَنَّ اللَّهَ هُوَ الْعَلِيُّ الْكَبِيرُ﴾",
            meal: "«Bu böyledir; çünkü Allah hakkın ta kendisidir. O'nu bırakıp yalvardıkları ise bâtılın ta kendisidir. Şüphesiz Allah yücedir, büyüktür.»",
            ref: "Hac, 62",
            body: "Müslüman, insanlar arasında yaygın olsa, toplum alışmış olsa ya da atalarından miras kalsa bile bu ibadetin <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıl</button> olduğuna inanır." } },
        { id: "b5d", label: "Başkası ibadetten hiçbir şeye layık değil",
          card: { tag: "Üçüncü anlam",
            ar: "﴿لَنْ يَسْتَنْكِفَ الْمَسِيحُ أَنْ يَكُونَ عَبْدًا لِلَّهِ وَلَا الْمَلَائِكَةُ الْمُقَرَّبُونَ﴾",
            meal: "«Mesih de, Allah'a yakın melekler de Allah'a kul olmaktan asla çekinmez.»",
            ref: "Nisâ, 172",
            body: "Makamı ne kadar yüksek olursa olsun —peygamber, melek ya da salih kişi— mahlûk Allah'ın kuludur ve ibadetten hiçbir şeye layık değildir." } }
      ]
    },
    {
      id: "b6", label: "Şer'î Deliller",
      children: [
        { id: "b6a", label: "Birinci delil · Hac, 62",
          card: { tag: "Birinci delil",
            ar: "﴿ذَٰلِكَ بِأَنَّ اللَّهَ هُوَ الْحَقُّ وَأَنَّ مَا يَدْعُونَ مِنْ دُونِهِ هُوَ الْبَاطِلُ وَأَنَّ اللَّهَ هُوَ الْعَلِيُّ الْكَبِيرُ﴾",
            meal: "«Bu böyledir; çünkü Allah hakkın ta kendisidir. O'nu bırakıp yalvardıkları ise bâtılın ta kendisidir.»",
            ref: "Hac, 62",
            body: "Delil yönü: Allah, kendisini bırakıp yalvarılan şeyleri <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıl</button> olarak nitelemiştir. Ayet sadece duayı terk etmeyi değil, <button type=\"button\" class=\"gl\" data-k=\"itikad\" aria-expanded=\"false\">itikadî</button> bir hakikati ortaya koyar." } },
        { id: "b6b", label: "İkinci delil · Nahl, 36",
          card: { tag: "İkinci delil",
            ar: "﴿وَلَقَدْ بَعَثْنَا فِي كُلِّ أُمَّةٍ رَسُولًا أَنِ اعْبُدُوا اللَّهَ وَاجْتَنِبُوا الطَّاغُوتَ﴾",
            meal: "«Andolsun ki her ümmete: Allah'a ibadet edin ve tâğuttan kaçının, diye bir peygamber gönderdik.»",
            ref: "Nahl, 36",
            body: "Delil yönü: Peygamberlerin daveti Allah'a ibadet ve <button type=\"button\" class=\"gl\" data-k=\"tagut\" aria-expanded=\"false\">tâğuttan</button> kaçınma üzerine kuruludur; tâğuttan kaçınmanın temeli, ona yapılan ibadetin <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıl</button> olduğuna inanmaktır." } },
        { id: "b6c", label: "Üçüncü delil · Bakara, 256",
          card: { tag: "Üçüncü delil",
            ar: "﴿فَمَنْ يَكْفُرْ بِالطَّاغُوتِ وَيُؤْمِنْ بِاللَّهِ فَقَدِ اسْتَمْسَكَ بِالْعُرْوَةِ الْوُثْقَى﴾",
            meal: "«Kim tâğutu inkâr edip Allah'a iman ederse, kopmayan sağlam bir kulpa yapışmıştır.»",
            ref: "Bakara, 256",
            body: "Delil yönü: Allah, <button type=\"button\" class=\"gl\" data-k=\"tagut\" aria-expanded=\"false\">tâğutu</button> inkârı kendisine imanla birlikte zikretmiştir. Birincisi tâğuta ibadetin <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıllığına</button>, ikincisi ibadete yalnızca Allah'ın layık olduğuna inanmayı gerektirir." } },
        { id: "b6d", label: "Dördüncü delil · Zuhruf, 26–27",
          card: { tag: "Dördüncü delil",
            ar: "﴿إِنَّنِي بَرَاءٌ مِمَّا تَعْبُدُونَ ۝ إِلَّا الَّذِي فَطَرَنِي فَإِنَّهُ سَيَهْدِينِ﴾",
            meal: "«Ben sizin taptıklarınızdan uzağım. Ancak beni yaratan müstesna; çünkü O beni doğru yola iletecektir.»",
            ref: "Zuhruf, 26–27",
            body: "Delil yönü: İbrahim aleyhisselam kavminin <button type=\"button\" class=\"gl\" data-k=\"mabud\" aria-expanded=\"false\">mabudlarından</button> uzak olduğunu bildirmiş ve yalnızca Allah'ı istisna etmiştir: O'ndan başkasından <button type=\"button\" class=\"gl\" data-k=\"nefy\" aria-expanded=\"false\">nefy</button>, yalnız O'na <button type=\"button\" class=\"gl\" data-k=\"isbat\" aria-expanded=\"false\">isbat</button>." } },
        { id: "b6e", label: "Beşinci delil · Târık hadisi",
          card: { tag: "Beşinci delil · Müslim, Îmân 23",
            ar: "«مَنْ قَالَ: لَا إِلَهَ إِلَّا اللَّهُ، وَكَفَرَ بِمَا يُعْبَدُ مِنْ دُونِ اللَّهِ، حَرُمَ مَالُهُ وَدَمُهُ، وَحِسَابُهُ عَلَى اللَّهِ»",
            meal: "«Kim Lâ ilâhe illallah der ve Allah'tan başka ibadet edilen şeyleri inkâr ederse, malı ve kanı haram olur; hesabı da Allah'a kalmıştır.»",
            ref: "Târık b. Eşyem el-Eşcaî (radıyallahu anh)",
            body: "Delil yönü: Peygamber ﷺ tevhid kelimesini, Allah'tan başka ibadet edilenleri inkârla birlikte zikretmiştir; bu kelimenin bir anlamı ve gereği vardır." } }
      ]
    },
    {
      id: "b7", label: "Uygulamalı Meseleler",
      children: [
        { id: "b7a", label: "Sadece terk neden yetmez?",
          card: { tag: "Mesele", title: "Sadece terk etmek neden yetmez?",
            body: "Kabirlere ibadetin bilinmediği bir toplumda büyüyen kişi bunu hiç yapmamış olabilir; terki çevre ve alışkanlıktan kaynaklanabilir. Bunu yapan bir topluma taşınırsa etkilenebilir. <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">Bâtıllığına</button> inanan ise bunun bir ülkeye ya da âdete bağlı olmayan, sabit bir şer'î hüküm olduğunu bilir." } },
        { id: "b7b", label: "İbadet çeşitleri",
          children: [
            { id: "b7b1", label: "Dua" },
            { id: "b7b2", label: "Kurban (zebh)" },
            { id: "b7b3", label: "Adak" },
            { id: "b7b4", label: "Secde" },
            { id: "b7b5", label: "Tevekkül, korku ve ümit" },
            { id: "b7b6", label: "Her fiil ibadet değildir",
              card: { tag: "İbadet çeşitleri hakkında uyarı", title: "Her şekil ibadet değildir",
                body: "Hazır ve gücü yeten birinden yardım istemek, yırtıcı hayvandan doğal korku, anne-baba ve evlada doğal sevgi ve âlimlere saygı ibadet değildir. Kastedilen, Allah'a has olan ya da ibadet maksadıyla yapılan şeylerdir." } }
          ] },
        { id: "b7c", label: "Tevhid kelimesi",
          card: { tag: "Lâ ilâhe illallah", title: "Hak olarak ibadet edilen ilah yalnızca Allah'tır",
            ar: "﴿فَمَنْ يَكْفُرْ بِالطَّاغُوتِ وَيُؤْمِنْ بِاللَّهِ فَقَدِ اسْتَمْسَكَ بِالْعُرْوَةِ الْوُثْقَى﴾",
            meal: "«Kim tâğutu inkâr edip Allah'a iman ederse, kopmayan sağlam bir kulpa yapışmıştır.»",
            ref: "Bakara, 256",
            body: "<button type=\"button\" class=\"gl\" data-k=\"tagut\" aria-expanded=\"false\">Tâğutu</button> inkâr <button type=\"button\" class=\"gl\" data-k=\"nefy\" aria-expanded=\"false\">nefye</button> (Lâ ilâhe), Allah'a iman ise <button type=\"button\" class=\"gl\" data-k=\"isbat\" aria-expanded=\"false\">isbata</button> (illallah) karşılık gelir." },
          children: [
            { id: "b7c1", label: "Lâ ilâhe → nefy → tâğutu inkâr" },
            { id: "b7c2", label: "illallah → isbat → Allah'a iman" }
          ] },
        { id: "b7d", label: "İbadet, mabud ve âbid",
          children: [
            { id: "b7d1", label: "İbadet: bâtıldır" },
            { id: "b7d2", label: "Mabud: beri olabilir",
              card: { tag: "Meseleler karıştırılmamalı", title: "Kendisine ibadet edilen, bundan beri olabilir",
                ar: "﴿مَا قُلْتُ لَهُمْ إِلَّا مَا أَمَرْتَنِي بِهِ أَنِ اعْبُدُوا اللَّهَ رَبِّي وَرَبَّكُمْ﴾",
                meal: "«Ben onlara sadece bana emrettiğin şeyi söyledim: Benim de Rabbim, sizin de Rabbiniz olan Allah'a ibadet edin.»",
                ref: "Mâide, 117",
                body: "Îsâ aleyhisselam değerli bir peygamberdir; Allah'ı bırakıp ona ibadet etmek <button type=\"button\" class=\"gl\" data-k=\"batil\" aria-expanded=\"false\">bâtıldır</button> ve o, kendisine ibadet edenlerden <button type=\"button\" class=\"gl\" data-k=\"beri\" aria-expanded=\"false\">beridir</button>." } },
            { id: "b7d3", label: "Âbid: şartları ve engelleri var",
              card: { tag: "Meseleler karıştırılmamalı", title: "Belirli kişiler hakkında hüküm",
                body: "Belirli kişiler hakkında hüküm vermenin, âlimlerin belirlediği şartları, engelleri ve ölçüleri vardır; bu hüküm yalnızca bu noktadan çıkarılamaz." } }
          ] }
      ]
    }
  ],
  jamia: "Tâğuta ibadetin bâtıl olduğuna itikad; Müslümanın, meselenin hakikatini anladıktan sonra, ibadete yalnızca Allah'ın layık olduğuna, O'ndan başkasına yöneltilen her ibadetin bâtıl olup şer'an geçersiz olduğuna ve makamı ya da salihliği ne kadar yüksek olursa olsun O'ndan başka hiçbir mahlûkun ibadetten hiçbir şeye layık olmadığına kalben kesin olarak inanmasıdır. Bu itikad sadece zihnî bir bilgi ya da dille söylenen bir söz değil; vahyin getirdiği hakka kalben kesin bir tasdiktir.",
  closing: "Allah Teâlâ'dan bize faydalı ilim, sahih itikad, sözde ve amelde ihlas nasip etmesini ve kendisine kavuşuncaya kadar bizi tevhid üzere sabit kılmasını dileriz."
};
window.LESSON.ui = {
  quizBtn: "Kendini dene", quizEb: "Anladığını sına", qOf: (i, n) => "Soru " + i + " / " + n,
  correct: "✓ Doğru cevap", wrong: "✗ Doğru cevap bu değil", next: "Sonraki soru", finish: "Sonucu göster",
  score: (s, n) => n + " sorudan " + s + " tanesine doğru cevap verdin", great: "Tebrikler, ders sağlam bir şekilde anlaşılmış.", good: "İyi; yanlış yaptığın kartları tekrar gözden geçir.", review: "Haritayı yeniden dolaşıp kendini bir kez daha sınaman faydalı olur.",
  retry: "Testi tekrarla", cont: "Kapanışa geç", back: "Haritaya dön",
  digits: n => String(n)
};
window.LESSON.quiz = [
  { q: "Bir kişinin, Allah'tan başkasına ibadetin bâtıl olduğunu bilmesi; bunu kalben tasdik etmeden yeterli midir?",
    o: ["Evet, bilgi tek başına yeterlidir", "Hayır; istenen kesin kalbî itikaddır", "Bunu diliyle söylemesi yeterlidir", "İbadeti fiilen terk etmesi yeterlidir"], a: 1,
    x: "Bilgi inkârla birlikte bulunabilir: «Kalpleri onlara kesin olarak inandığı halde... inkâr ettiler.» (Neml, 14)" },
  { q: "«Allah'tan başkasına ibadetin bâtıl olduğunu zannediyorum» diyen kişinin durumu nedir?",
    o: ["Kesin itikad", "Şek: eşit iki ihtimal", "Zan: karşıt ihtimal devam ederken ağır basan görüş", "Vehim: zayıf ihtimal"], a: 2,
    x: "Zan, karşıt ihtimali ortadan kaldırmayan bir tercihtir; tevhidin aslında ise ancak kesinlik yeterlidir." },
  { q: "Her kesin itikad doğru mudur?",
    o: ["Hayır; istenen, hakka uygun kesinliktir", "Evet, sahibi kesin olduğu sürece", "Evet, atalardan miras kaldıysa", "Hayır, çünkü kesinlik kötüdür"], a: 0,
    x: "İnsan bâtıl bir şeye de kesin olarak inanabilir; tevhidde istenen, içeriği vahye uygun olan kalbî kesinliktir." },
  { q: "Kabirlere ibadetin bilinmediği bir yerde büyüdüğü için hiç yapmamış biri; bu terk tek başına onun bâtıllığına inandığını gösterir mi?",
    o: ["Evet, terk her zaman yeterli delildir", "Evet, terk uzun sürdüyse", "Terkin hiçbir önemi yoktur", "Hayır; terk çevre ve alışkanlıktan kaynaklanabilir"], a: 3,
    x: "Görünürdeki terk farklı sebeplerden olabilir; bu nokta ise kalbin kesin olarak inandığı şeyle ilgilidir." },
  { q: "Aşağıdakilerden hangisi aslında ibadet değildir?",
    o: ["İbadet maksadıyla secde etmek", "Hazır ve gücü yeten birinden yardım istemek", "İbadet maksadıyla adak adamak", "İbadet olan dua"], a: 1,
    x: "Hazır ve gücü yeten birinden yardım istemek olağan bir fiildir; kastedilen, Allah'a has olan ya da ibadet maksadıyla yapılan şeylerdir." },
  { q: "«Lâ ilâhe illallah» kelimesinin hangi kısmı tâğutu inkâra karşılık gelir?",
    o: ["«illallah»: isbat", "«Lâ ilâhe»: nefy", "Ayrım yapmadan kelimenin tamamı", "Aralarında bir ilişki yoktur"], a: 1,
    x: "Nefy olan «Lâ ilâhe» tâğutu inkâra, isbat olan «illallah» ise Allah'a imana karşılık gelir." },
  { q: "Allah'ı bırakıp Îsâ aleyhisselama ibadet etmenin doğru hükmü nedir?",
    o: ["İbadet bâtıldır ve Îsâ bundan beridir", "Makamı yüksek olduğu için ibadet sahihtir", "İbadet bâtıldır ve Îsâ buna razıdır", "Hakkında hiçbir hüküm verilmez"], a: 0,
    x: "İbadetin bâtıllığı, mabud hakkındaki hükümden farklıdır: «Ben onlara sadece bana emrettiğin şeyi söyledim...» (Mâide, 117)" },
  { q: "«İtikad» kelimesinin sözlükteki kökü nedir?",
    o: ["«Akıl» kökünden: idrak ve anlama", "«Akd» kökünden: bağlamak, sıkıca düğümlemek ve sağlamlaştırmak", "«Kuûd» kökünden: bir yerde oturup kalmak", "Sözlükte bir kökü yoktur"], a: 1,
    x: "Akd, sözlükte bağlamak, düğümlemek ve sağlamlaştırmaktır; itikad, kalbin üzerine düğümlendiği ve yerleştiği bir anlamdır, gelip geçici bir düşünce değildir." },
  { q: "Aşağıdakilerden hangisi itikadın tanımındaki unsurlardan değildir?",
    o: ["Kesinlik (cezm)", "Kalbî tasdik", "Yerleşiklik ve kalbin mutmain olması", "İki ihtimal arasında tereddüt"], a: 3,
    x: "İtikad: bir şeye kesin olarak ve kalben tasdik ederek inanmak; öyle ki kalpte yerleşsin ve kalp ona mutmain olsun. Tereddüt, kesinliğin zıddıdır." },
  { q: "Şek ile vehim arasındaki fark nedir?",
    o: ["Aralarında fark yoktur", "Şek ağır basan ihtimal, vehim ise yakîndir", "Şek eşit iki ihtimal, vehim ise zayıf ihtimaldir", "Vehim eşit iki ihtimal, şek ise zayıf ihtimaldir"], a: 2,
    x: "Şek: iki eşit ihtimal arasında kalmak. Vehim: karşıtından daha zayıf olan ihtimal." },
  { q: "Münafıklar «Şahitlik ederiz ki sen elbette Allah'ın Resulüsün» dedikleri halde Allah onları neden yalancı olarak niteledi?",
    o: ["Çünkü sözleri kendi başına bâtıldı", "Çünkü kalpleri dillerinin söylediğini tasdik etmiyordu", "Çünkü Peygamber ﷺ'i tanımıyorlardı", "Çünkü bunu uygun olmayan bir vakitte söylediler"], a: 1,
    x: "Sözleri kendi başına doğrudur; fakat kalplerinde ona uygun bir tasdik yoktu. Söz tek başına yetmez." },
  { q: "Şeyh neden «terk etmen»den önce «inanman» ile başladı?",
    o: ["Çünkü terk istenmez", "Çünkü itikad terke gerek bırakmaz", "Çünkü sıralamanın bir anlamı yoktur", "Çünkü önce kalpte yerleşen şey kastedilir"], a: 3,
    x: "Şeyhin ifadesi itikad ile başlar; çünkü kalbin ameli asıldır, terk ise onun sonucu olarak gelir." },
  { q: "«الَّذِينَ يَظُنُّونَ أَنَّهُمْ مُلَاقُو رَبِّهِمْ» (Bakara, 46) ayetinde «zan» ne anlama gelir?",
    o: ["Yakîn", "Şek", "Vehim", "Yalnızca ağır basan ihtimal"], a: 0,
    x: "Yani yakînen bilirler; Kur'an'da zan, yakîn anlamına gelebilir. Usul ıstılahı, kelimenin geçtiği her yere uygulanmaz." },
  { q: "İnsanlar arasında yayılmış ve atalardan miras kalmış, Allah'tan başkasına yapılan bir ibadetin hükmü nedir?",
    o: ["Yaygın olduğu için sahihtir", "Yaygın olsa ya da miras kalsa da bâtıldır", "Eskiyse sahihtir", "Hakkında hüküm verilmez"], a: 1,
    x: "«O'nu bırakıp yalvardıkları ise bâtılın ta kendisidir» (Hac, 62); yapanların çokluğu, âdet ve miras bâtılı hak yapmaz." },
  { q: "İbrahim aleyhisselamın «Ben sizin taptıklarınızdan uzağım. Ancak beni yaratan müstesna» sözünün delil yönü nedir?",
    o: ["Yalnızca kavminden mekân olarak ayrılması", "Allah ile birlikte başkasına ibadetin caizliği", "İbadetin Allah'tan başkasından nefyi ve yalnız O'na isbatı", "Ayetin yalnız İbrahim'e has olması"], a: 2,
    x: "Kavminin mabudlarından uzak olduğunu bildirdi ve yalnızca Allah'ı istisna etti: O'ndan başkasından nefy, yalnız O'na isbat." }
];
window.LESSON.ui.letters = ["A", "B", "C", "D"];

/* ===== 2. ders ===== */
window.LESSON.short = "1 · İtikad";
window.LESSON.eb = "Tâğutu inkârın keyfiyeti · Birinci husus";
window.LESSON.h1 = "Tâğuta İbadetin Bâtıl Olduğuna İtikad";
window.LESSON.lead = "Dersin etkileşimli haritası: Birbirinden doğan dallar; itikadın anlamından delillerine ve meselelerine kadar.";
window.LESSON.n=1;window.LESSON.series="taghut";
window.LESSONS=[window.LESSON];
