P('A', 7, '選擇 1', 'm9', r"直角三角形 $ABC$ 中，$\overline{AB}=3$，$\overline{BC}=5$，$\overline{AC}=4$，$\overline{AD}$ 為斜邊上的高，則 $\overline{AD}=$？", [r'$\frac{6}{5}$', r'$\frac{9}{5}$', r'$\frac{12}{5}$', r'$\frac{16}{5}$'], 2, r"""
考點：斜邊上的高 $=\frac{\text{兩股乘積}}{\text{斜邊}}$。
斜邊是最長的 $\overline{BC}=5$，兩股 3、4
$\overline{AD}=\frac{3\times4}{5}=\frac{12}{5}$""")
P('A', 7, '選擇 2', 'm7', r"下列敘述何者正確？", [r'$\sqrt{5}$、$\sqrt{12}$、$\sqrt{17}$ 為直角三角形的三邊長', r'若直角三角形的三邊長分別為 $a$、$b$、$c$，則 $a^2+b^2=c^2$', r'若直角三角形的三邊長分別為 $3a$、$4b$、$5c$，則 $(3a)^2+(4b)^2=(5c)^2$', '若直角三角形的兩股長分別為 7、25，則斜邊等於 24'], 0, r"""
考點：畢氏定理要先確定哪一邊是斜邊。
(A) $5+12=17$ → 是直角三角形 ✔
(B)(C) 沒說 $c$、$5c$ 是斜邊，不一定成立。
(D) 兩股 7、25，斜邊 $=\sqrt{49+625}=\sqrt{674}$，不是 24（斜邊一定比股長）。""")
P('A', 7, '選擇 3', 'm10', r"下列哪一點與坐標平面上原點的距離最遠？", ['$(5,-5)$', '$(3,3.5)$', '$(0,-7)$', '$(-4,-6)$'], 3, r"""
考點：與原點距離 $=\sqrt{x^2+y^2}$，比較 $x^2+y^2$ 即可。
(A) $50$　(B) $9+12.25=21.25$　(C) $49$　(D) $16+36=52$ → 最遠""")
P('A', 7, '選擇 4', 'm7', r"若直角三角形的三邊長為 5、12、$x$，則 $x=$？", ['$13$', r'$\sqrt{119}$', r'$13$ 或 $\sqrt{119}$', '無法判斷'], 2, r"""
考點：沒說哪一邊是斜邊，要分兩種情況。
$x$ 是斜邊：$x=\sqrt{25+144}=13$
12 是斜邊：$x=\sqrt{144-25}=\sqrt{119}$
★ 不要看到 5、12 就反射寫 13。""")
P('A', 7, '選擇 5', 'm7', r"$\triangle ABC$ 中，已知 $\angle C=54^\circ$，且 $\angle A:\angle B=5:2$，則下列何者正確？", [r'$\overline{AB}^2+\overline{AC}^2=\overline{BC}^2$', r'$\overline{AB}^2+\overline{BC}^2=\overline{AC}^2$', r'$\overline{AC}^2+\overline{BC}^2=\overline{AB}^2$', r'$\overline{AB}+\overline{BC}=\overline{AC}$'], 0, r"""
考點：先求出直角，再找斜邊（直角對面的邊）。
$\angle A+\angle B=180^\circ-54^\circ=126^\circ$，$\angle A=126^\circ\times\frac{5}{7}=90^\circ$
$\angle A$ 是直角 → 斜邊是 $\overline{BC}$：$\overline{AB}^2+\overline{AC}^2=\overline{BC}^2$""")
P('A', 7, '選擇 6', 'm7', r"四邊形 $ABCD$ 中，$\angle A=\angle C=90^\circ$。若 $\overline{BC}=\overline{CD}=5$，$\overline{AD}=2$，則 $\overline{AB}$ 長度的範圍為何？", [r'$5<\overline{AB}<6$', r'$6<\overline{AB}<7$', r'$7<\overline{AB}<8$', r'$8<\overline{AB}<9$'], 1, r"""
考點：連 $\overline{BD}$，兩個直角三角形共用斜邊。
$\overline{BD}^2=5^2+5^2=50$
$\overline{AB}^2=50-2^2=46$ → $\overline{AB}=\sqrt{46}$
$36<46<49$ → $6<\overline{AB}<7$""")
P('A', 7, '選擇 7', 'm10', r"坐標平面上有 $A(1,3)$、$B(2,5)$ 兩點，則下列各組兩點間的距離何者與 $\overline{AB}$ 不相等？", ['$(3,1)$、$(5,2)$', '$(-1,-3)$、$(-2,-5)$', '$(1+50,3+80)$、$(2+50,5+80)$', r'$(1\times11,3\times11)$、$(2\times11,5\times11)$'], 3, r"""
考點：距離只看 $x$ 差、$y$ 差。
$\overline{AB}$：$x$ 差 1、$y$ 差 2 → $\sqrt{5}$
(A) 差 2、1 → $\sqrt{5}$；(B) 差 1、2 → $\sqrt{5}$；(C) 平移，差不變 → $\sqrt{5}$
(D) 差 11、22 → $11\sqrt{5}$，不相等
★ 平移不改變距離；放大 11 倍距離也放大 11 倍。""")
P('A', 7, '選擇 8', 'm7', r"兩個正方形重疊：正方形 $ABDE$ 的面積為 169 平方公分，正方形 $BCFG$ 的面積為 144 平方公分，$A$ 點在 $\overline{CF}$ 上，且 $\angle ACB=90^\circ$，則 $\overline{AF}$ 的長度為多少公分？", ['$5$', '$6$', '$7$', '$8$'], 2, r"""
考點：正方形邊長＋畢氏定理。
$\overline{AB}=13$，$\overline{BC}=\overline{CF}=12$
$\triangle ABC$：$\overline{AC}=\sqrt{169-144}=5$
$\overline{AF}=\overline{CF}-\overline{AC}=12-5=7$""")
P('A', 7, '選擇 9', 'm10', r"陳博士發明一款海洋探測器，當船隻與探測器的距離不超過 50 公里時，探測器會發出聲音通知。以探測器為坐標平面上的原點，單位長為 1 公里。若有一艘船隻位於 $(35,35)$，則此船隻與探測器距離多少公里？此時探測器是否會發出聲音通知？", [r'距離 $35\sqrt{2}$ 公里，會發出聲音通知', r'距離 $35\sqrt{3}$ 公里，會發出聲音通知', r'距離 $35\sqrt{2}$ 公里，不會發出聲音通知', r'距離 $35\sqrt{3}$ 公里，不會發出聲音通知'], 0, r"""
考點：與原點的距離。
$\sqrt{35^2+35^2}=35\sqrt{2}=\sqrt{2450}$
$2450<2500=50^2$ → 距離小於 50 公里，會發出通知""")
P('A', 7, '選擇 10', 'm10', r"承上題（探測器在原點，距離 50 公里以內會通知），若有一艘船隻位於 $(100,240)$，並以時速 105 公里直線往探測器前進，則幾小時後，探測器會開始發出聲音通知？", ['$1.5$', '$2$', '$2.5$', '$3$'], 1, r"""
考點：距離→要走多遠→時間。
距離 $=\sqrt{100^2+240^2}=260$（5-12-13 放大 20 倍）
要走到距離 50 公里處：$260-50=210$ 公里
時間 $=210\div105=2$（小時）""")
P('A', 7, '填充 1', 'm7', r"小鶯將 $\overline{AD}=100$ 公分、$\overline{AB}=80$ 公分的長方形色紙 $ABCD$ 摺疊（摺痕 $\overline{AE}$，$E$ 在 $\overline{CD}$ 上），使得頂點 $D$ 落在 $\overline{BC}$ 上的 $F$ 點，則 $\overline{EF}=$ 多少公分？", [], 0, r"""
考點：摺疊後 $\overline{AF}=\overline{AD}$、$\overline{EF}=\overline{DE}$。
$\overline{AF}=100$，$\overline{BF}=\sqrt{100^2-80^2}=60$ → $\overline{CF}=100-60=40$
設 $\overline{EF}=\overline{DE}=x$，$\overline{EC}=80-x$
$x^2=40^2+(80-x)^2$ → $0=1600+6400-160x$ → $x=50$""", ans='$50$ 公分')
P('A', 7, '填充 2', 'm9', r"在坐標平面上，原點 $O$ 到方程式 $x+y=8$ 的圖形的最短距離為何？", [], 0, r"""
考點：直線與兩軸圍成直角三角形，求斜邊上的高。
與兩軸交於 $(8,0)$、$(0,8)$，兩股 8、8，斜邊 $8\sqrt{2}$
距離 $=\frac{8\times8}{8\sqrt{2}}=\frac{8}{\sqrt{2}}=4\sqrt{2}$""", ans=r'$4\sqrt{2}$')
P('A', 7, '填充 3', 'm7', r"某款平板電腦的螢幕是長方形，其長寬比為 $4:3$，若對角線長為 15 吋，則此平板電腦螢幕面積為多少平方吋？", [], 0, r"""
考點：長寬比＋畢氏定理。
設長 $4k$、寬 $3k$：$(4k)^2+(3k)^2=15^2$ → $25k^2=225$ → $k=3$
面積 $=12\times9=108$""", ans='$108$ 平方吋')
P('A', 7, '填充 4', 'm7', r"振益、學俄兩人騎腳踏車從學校大門口同時出發，振益以每小時 16 公里的速率向南行，學俄以每小時 12 公里的速率向東行，則幾小時之後兩人相距 72 公里？", [], 0, r"""
考點：南、東方向互相垂直。
$t$ 小時後：$(16t)^2+(12t)^2=72^2$ → $400t^2=5184$ → $20t=72$ → $t=3.6$""", ans='$3.6$ 小時')
P('A', 7, '填充 5', 'm8', r"以四個完全相同的直角三角形和一個小正方形，組合成一個大正方形（弦圖）。已知直角三角形的兩股分別是 20 公分和 15 公分，則大、小兩正方形的邊長相差多少公分？", [], 0, r"""
考點：弦圖——大正方形邊長＝斜邊，小正方形邊長＝兩股差。
大正方形邊長 $=\sqrt{20^2+15^2}=25$
小正方形邊長 $=20-15=5$
相差 $25-5=20$""", ans='$20$ 公分')
P('A', 7, '計算 1', 'm9', r"$\triangle ABC$ 中，$\overline{AB}=13$，$\overline{BC}=14$，$\overline{AC}=15$，$\overline{AH}$ 是 $\overline{BC}$ 上的高。\n(1) $\overline{AH}$ 的長度為何？\n(2) 利用 (1) 的結果，求 $\triangle ABC$ 中，$\overline{AC}$ 上的高為多少？", [], 0, r"""
考點：高切出兩個直角三角形；同一個三角形面積相等。
(1) 設 $\overline{BH}=x$，$\overline{CH}=14-x$
$13^2-x^2=15^2-(14-x)^2$ → $169-x^2=225-196+28x-x^2$ → $28x=140$ → $x=5$
$\overline{AH}=\sqrt{169-25}=12$
(2) 面積 $=\frac{14\times12}{2}=84$；設 $\overline{AC}$ 上的高為 $y$：$\frac{15y}{2}=84$ → $y=\frac{56}{5}$""", ans=r'(1) $12$　(2) $\frac{56}{5}$')
P('A', 7, '計算 2', 'm9', r"一直線通過 $A(-5\sqrt{2},0)$，且交 $y$ 軸（正向）於 $B$ 點，若 $\overline{AB}=5\sqrt{3}$：\n(1) $B$ 點坐標為何？\n(2) $O$ 點到此直線的距離為多少？", [], 0, r"""
考點：畢氏定理＋斜邊上的高。
(1) $\overline{OB}^2=(5\sqrt{3})^2-(5\sqrt{2})^2=75-50=25$ → $\overline{OB}=5$，$B(0,5)$
(2) 距離 $=\frac{\overline{OA}\times\overline{OB}}{\overline{AB}}=\frac{5\sqrt{2}\times5}{5\sqrt{3}}=\frac{5\sqrt{2}}{\sqrt{3}}=\frac{5\sqrt{6}}{3}$""", ans=r'(1) $(0,5)$　(2) $\frac{5\sqrt{6}}{3}$')
P('A', 7, '計算 3', 'm7', r"靜萍將一竹竿在離牆腳 7 公尺處斜放在牆邊，此時竹竿頂剛好離地面 24 公尺。\n(1) 此竹竿長為多少公尺？\n(2) 今移動此竹竿使它在離牆腳 15 公尺處斜放，此時竹竿頂離地面多少公尺？", [], 0, r"""
考點：竹竿長不變。
(1) $\sqrt{7^2+24^2}=25$（公尺）
(2) $\sqrt{25^2-15^2}=\sqrt{400}=20$（公尺）""", ans=r'(1) $25$ 公尺　(2) $20$ 公尺')
P('A', 7, 'B填充 1', 'm7', r"等腰直角三角形 $ABC$ 中，$\angle B=90^\circ$，$\overline{AB}=\overline{BC}=14$，$D$ 在 $\overline{AB}$ 上、$E$ 在 $\overline{AC}$ 上，將 $\triangle ADE$ 沿 $\overline{DE}$ 對摺，使 $A$ 點落在 $\overline{BC}$ 的中點 $F$，則 $\overline{BD}=$？", [], 0, r"""
考點：摺疊後 $\overline{DF}=\overline{AD}$。
設 $\overline{BD}=x$，$\overline{DF}=\overline{AD}=14-x$，$\overline{BF}=7$
$\triangle BDF$：$x^2+7^2=(14-x)^2$ → $x^2+49=196-28x+x^2$ → $28x=147$ → $x=\frac{21}{4}$""", ans=r'$\frac{21}{4}$')
P('A', 7, 'B填充 2', 'm7', r"四邊形 $ABCD$ 中，$\angle B=\angle C=90^\circ$，$E$ 在 $\overline{BC}$ 上，$F$ 在 $\overline{AE}$ 上，$\overline{DF}\perp\overline{AE}$。若 $\overline{AB}=4$，$\overline{BE}=3$，$\overline{CE}=2$，$\overline{CD}=3$，$\overline{DF}=\frac{17}{5}$，則 $\overline{AF}=$？", [], 0, r"""
考點：連 $\overline{DE}$，用兩次畢氏定理。
$\overline{AE}=\sqrt{4^2+3^2}=5$，$\overline{DE}=\sqrt{2^2+3^2}=\sqrt{13}$
$\triangle DEF$：$\overline{EF}=\sqrt{13-\left(\frac{17}{5}\right)^2}=\sqrt{\frac{325-289}{25}}=\frac{6}{5}$
$\overline{AF}=5-\frac{6}{5}=\frac{19}{5}$""", ans=r'$\frac{19}{5}$')
P('A', 7, 'B填充 3', 'm7', r"半圓 $O$ 的半徑為 17，$B$、$C$、$E$ 依序在直徑上（$O$ 為圓心，$E$ 在半圓上），$A$、$D$ 在半圓弧上，$\overline{AB}\perp\overline{OE}$，$\overline{DC}\perp\overline{OE}$，$\overline{AB}=15$，$\overline{DC}=8$，$\overline{CE}=2$，則 $\overline{AD}=$？", [], 0, r"""
考點：半徑都是 17；連 $\overline{OA}$。
$\overline{OB}=\sqrt{17^2-15^2}=8$
$\overline{OC}=\overline{OE}-\overline{CE}=17-2=15$ → $\overline{BC}=15-8=7$
$A$、$D$ 的高度差 $=15-8=7$，水平距離 $=\overline{BC}=7$
$\overline{AD}=\sqrt{7^2+7^2}=7\sqrt{2}$""", ans=r'$7\sqrt{2}$')
P('A', 7, 'B填充 4', 'm9', r"正方形 $ABCD$ 外有一個 $\triangle ABO$。固定 $B$ 點，將 $\triangle ABO$ 依逆時針方向旋轉，使得 $\overline{AB}$ 與 $\overline{BC}$ 重疊，形成新的 $\triangle BCP$。若 $\overline{OB}=4$，則 $\overline{OP}=$？$B$ 點到 $\overline{OP}$ 的距離為何？", [], 0, r"""
考點：旋轉 $90^\circ$ 後 $\overline{BP}=\overline{BO}$，且 $\angle OBP=90^\circ$。
$\triangle OBP$ 是等腰直角三角形，兩股都是 4
$\overline{OP}=4\sqrt{2}$
$B$ 到 $\overline{OP}$ 的距離（斜邊上的高）$=\frac{4\times4}{4\sqrt{2}}=2\sqrt{2}$""", ans=r'$4\sqrt{2}$、$2\sqrt{2}$')
