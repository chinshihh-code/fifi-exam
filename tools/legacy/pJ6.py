P('J', 6, '選擇 1', 'm5', r"算式 $2\sqrt8+3\sqrt{27}-\sqrt{18}+2\sqrt{12}$ 之值為何？", [r'$7\sqrt2+13\sqrt3$', r'$\sqrt2+13\sqrt3$', r'$\sqrt2+\sqrt3$', r'$7\sqrt2+\sqrt3$'], 1, r"""
先化簡：$4\sqrt2+9\sqrt3-3\sqrt2+4\sqrt3=\sqrt2+13\sqrt3$""")
P('J', 6, '選擇 2', 'm6', r"已知 $\sqrt2\approx1.414$，若 $\sqrt2$ 的小數部分是 $a$，且 $\sqrt{50}$ 的小數部分是 $b$，則 $a\times b$ 之值為何？", ['$0.032$', '$0.02898$', '$0$', r'$17-12\sqrt2$'], 3, r"""
$1<\sqrt2<2$ → $a=\sqrt2-1$；$7<\sqrt{50}<8$ → $b=\sqrt{50}-7=5\sqrt2-7$
$ab=(\sqrt2-1)(5\sqrt2-7)=10-7\sqrt2-5\sqrt2+7=17-12\sqrt2$""")
P('J', 6, '選擇 3', 'm2', r"算式 $\sqrt{1\frac{9}{16}}+\sqrt{4\frac{25}{36}}$ 之值為何？", [r'$2\frac{5}{12}$', r'$3\frac{5}{12}$', r'$4\frac{7}{12}$', r'$5\frac{7}{12}$'], 1, r"""
先化成假分數！$\sqrt{\frac{25}{16}}+\sqrt{\frac{169}{36}}=\frac54+\frac{13}{6}=\frac{41}{12}=3\frac{5}{12}$
★ 易錯：不能直接寫成 $1\frac34+2\frac56$。""")
P('J', 6, '選擇 4', 'm6', r"已知甲 $=7+\sqrt{10}$、乙 $=5+\sqrt{34}$、丙 $=3+5\sqrt2$，判斷甲、乙、丙三數的大小關係為何？", ['甲＞乙＞丙', '甲＞丙＞乙', '乙＞甲＞丙', '丙＞乙＞甲'], 2, r"""
比平方：甲² $=59+14\sqrt{10}=59+\sqrt{1960}$
乙² $=59+10\sqrt{34}=59+\sqrt{3400}$
丙² $=9+50+30\sqrt2=59+\sqrt{1800}$ → 乙＞甲＞丙""")
P('J', 6, '選擇 5', 'm4', r"若 $\dfrac{\sqrt3-3}{\sqrt3}=a+b\sqrt3$，且 $a$、$b$ 皆為整數，則 $a-b$ 之值為何？", [r'$\frac12$', r'$-\frac12$', '$2$', '$-2$'], 2, r"""
上下乘 $\sqrt3$：$\frac{3-3\sqrt3}{3}=1-\sqrt3$ → $a=1$，$b=-1$ → $a-b=2$""")
P('J', 6, '選擇 6', 'm2', r"小庭拿一張邊長為 $\sqrt7$ 公分的正方形紙片和一張寬為 $\sqrt7$ 公分的長方形紙片，將這兩張紙片拼湊成一個長方形（不重疊、不裁剪），若總面積為 28 平方公分，則長方形紙片的長為多少公分？", [r'$2\sqrt7$', r'$3\sqrt7$', r'$4\sqrt7$', r'$2\sqrt7+7$'], 1, r"""
設長方形紙片長 $x$：$(\sqrt7+x)\times\sqrt7=28$
$\sqrt7+x=\frac{28}{\sqrt7}=4\sqrt7$ → $x=3\sqrt7$""")
P('J', 6, '選擇 7', 'm4', r"算式 $\dfrac{4}{\sqrt7-\sqrt5}-\sqrt{20}$ 之值為何？", [r'$\sqrt5$', r'$2\sqrt5$', r'$2\sqrt7$', r'$3\sqrt7$'], 2, r"""
$\frac{4(\sqrt7+\sqrt5)}{7-5}=2\sqrt7+2\sqrt5$
減 $\sqrt{20}=2\sqrt5$ → $2\sqrt7$""")
P('J', 6, '選擇 8', 'm6', r"由於 $1<\sqrt2<2$，我們可知 $\sqrt2$ 的整數部分是 1，小數部分是 $\sqrt2-1$。若 $5+\sqrt7$ 的小數部分是 $a$，且 $5-\sqrt7$ 的小數部分是 $b$，則 $a+b$ 之值為何？", ['$1$', r'$\frac52$', r'$\sqrt7$', r'$\frac{\sqrt7}{2}$'], 0, r"""
$2<\sqrt7<3$
$7<5+\sqrt7<8$ → $a=5+\sqrt7-7=\sqrt7-2$
$2<5-\sqrt7<3$ → $b=5-\sqrt7-2=3-\sqrt7$
$a+b=1$""")
P('J', 6, '選擇 9', 'm4', r"已知一長方形的寬為 $(\sqrt6-2)$ 且面積為 10，若有一正方形與此長方形的周長相等，則正方形的面積為何？", [r'$60+18\sqrt6$', r'$60+24\sqrt6$', r'$70+12\sqrt6$', r'$70+24\sqrt6$'], 3, r"""
長 $=\frac{10}{\sqrt6-2}=\frac{10(\sqrt6+2)}{6-4}=5\sqrt6+10$
長方形周長 $=2(6\sqrt6+8)$ → 正方形邊長 $=\frac{2(6\sqrt6+8)}{4}=3\sqrt6+4$
面積 $=(3\sqrt6+4)^2=54+24\sqrt6+16=70+24\sqrt6$""")
P('J', 6, '選擇 10', 'm5', r"育賢有甲、乙、丙三張正方形紙卡，其邊長分別為 $\sqrt{48}$、$\sqrt{27}$、$\sqrt{12}$。他先放甲紙卡在桌上，之後再將乙、丙兩紙卡疊在甲上面：乙對齊甲的左下角，丙緊貼乙的右邊、底邊對齊。則丙紙卡超出甲紙卡部分（長方形 $ABCD$）的面積為何？", ['$6$', '$7$', '$8$', '$9$'], 0, r"""
$\sqrt{48}=4\sqrt3$，$\sqrt{27}=3\sqrt3$，$\sqrt{12}=2\sqrt3$
超出寬 $\overline{BC}=3\sqrt3+2\sqrt3-4\sqrt3=\sqrt3$，高 $\overline{CD}=2\sqrt3$
面積 $=\sqrt3\times2\sqrt3=6$""")
P('J', 6, '選擇 11', 'm5', r"正方形 $ABCD$ 為一水池，昆霖從 $B$ 點出發沿著水池邊長依逆時針方向前進，經由 $C$、$D$ 兩點最後到達 $\overline{AD}$ 上的 $E$ 點。若水池面積為 90 平方公尺，$\overline{AE}=\sqrt{10}$ 公尺，則昆霖共走了多少公尺？", [r'$6\sqrt{10}$', r'$7\sqrt{10}$', r'$8\sqrt{10}$', r'$9\sqrt{10}$'], 2, r"""
邊長 $\sqrt{90}=3\sqrt{10}$，$\overline{DE}=3\sqrt{10}-\sqrt{10}=2\sqrt{10}$
共走 $3\sqrt{10}+3\sqrt{10}+2\sqrt{10}=8\sqrt{10}$""")
P('J', 6, '選擇 12', 'm5', r"承上題（正方形邊長 $3\sqrt{10}$、$\overline{DE}=2\sqrt{10}$），連接 $\overline{BE}$，求梯形 $BCDE$ 的面積為多少平方公尺？", [r'$5\sqrt{10}$', r'$\frac{15\sqrt{10}}{2}$', '$60$', '$75$'], 3, r"""
$\frac{(\overline{DE}+\overline{BC})\times\overline{CD}}{2}=\frac{5\sqrt{10}\times3\sqrt{10}}{2}=\frac{150}{2}=75$""")
P('J', 6, '填充 1', 'm5', r"計算 $4\sqrt3\times(4\sqrt{12}-2\sqrt3-5\sqrt3)$。", [], 0, r"""
括號內：$8\sqrt3-2\sqrt3-5\sqrt3=\sqrt3$
$4\sqrt3\times\sqrt3=12$""", ans='$12$')
P('J', 6, '填充 2', 'm6', r"已知 $\sqrt6\approx2.45$，計算 $\sqrt{6\frac23}\div\sqrt{3\frac35}$ 的近似值到小數點後第一位。（採用四捨五入法）", [], 0, r"""
$\sqrt{\frac{20}{3}\times\frac{5}{18}}=\sqrt{\frac{50}{27}}=\frac{5\sqrt2}{3\sqrt3}=\frac{5\sqrt6}{9}\approx\frac{12.25}{9}\approx1.36$ → 1.4""", ans='$1.4$')
P('J', 6, '填充 3', 'm5', r"計算 $\sqrt{12}(3\sqrt2-2\sqrt{18})-4\sqrt2(\sqrt{45}-\sqrt{27})$。", [], 0, r"""
$2\sqrt3(3\sqrt2-6\sqrt2)-4\sqrt2(3\sqrt5-3\sqrt3)$
$=-6\sqrt6-12\sqrt{10}+12\sqrt6=6\sqrt6-12\sqrt{10}$""", ans=r'$6\sqrt6-12\sqrt{10}$')
P('J', 6, '填充 4', 'm4', r"計算 $\dfrac{\sqrt6+2\sqrt2}{\sqrt3+2}-\dfrac{1}{\sqrt3-\sqrt2}$。", [], 0, r"""
$\frac{\sqrt2(\sqrt3+2)}{\sqrt3+2}=\sqrt2$；$\frac{1}{\sqrt3-\sqrt2}=\sqrt3+\sqrt2$
$\sqrt2-\sqrt3-\sqrt2=-\sqrt3$""", ans=r'$-\sqrt3$')
P('J', 6, '填充 5', 'm1', r"若 $a$ 為正數且 $(a+\sqrt{17})^2=68$，又 $b$ 為負數且 $(b+2)^2=17$，則 $a+b$ 之值為何？", [], 0, r"""
$a+\sqrt{17}=\pm\sqrt{68}=\pm2\sqrt{17}$ → $a=\sqrt{17}$（$-3\sqrt{17}$ 不合）
$b+2=\pm\sqrt{17}$ → $b=-2-\sqrt{17}$（$-2+\sqrt{17}>0$ 不合）
$a+b=-2$""", ans='$-2$')
P('J', 6, '填充 6', 'm5', r"正方形 $ABCD$ 的面積為 12。從 $\overline{AD}$ 上一點 $O$ 往下作鉛直線到 $\overline{BC}$ 上的 $U$；從 $\overline{AB}$ 上一點 $T$ 往右作水平線，兩線交於 $Q$，使 $BUQT$ 為正方形（左下角）。右上方以 $O$、$Q$ 為兩個角的正方形（邊長 $\overline{OQ}$）中，挖去一個以 $Q$ 為左下角的正方形 $PQRS$。已知 $\overline{QR}=\sqrt3$，$\overline{OP}=\sqrt2$，灰色部分＝右上方大正方形挖去 $PQRS$ 後的區域，加上左下角正方形 $BUQT$。求灰色部分面積。", [], 0, r"""
$\overline{OQ}=\overline{OP}+\overline{PQ}=\sqrt2+\sqrt3$
$\overline{BT}=\overline{AB}-\overline{AT}=\sqrt{12}-(\sqrt3+\sqrt2)=\sqrt3-\sqrt2$
灰色 $=(\sqrt3+\sqrt2)^2-(\sqrt3)^2+(\sqrt3-\sqrt2)^2$
$=(5+2\sqrt6)-3+(5-2\sqrt6)=7$""", ans='$7$')
P('J', 6, '填充 7', 'm4', r"計算 $\dfrac{2}{1+\sqrt3}+\dfrac{2}{\sqrt3+\sqrt5}+\dfrac{2}{\sqrt5+\sqrt7}+\cdots+\dfrac{2}{\sqrt{35}+\sqrt{37}}$。", [], 0, r"""
每一項有理化：$\frac{2}{\sqrt{a}+\sqrt{a+2}}=\frac{2(\sqrt{a+2}-\sqrt a)}{2}=\sqrt{a+2}-\sqrt a$
相加後中間全部消掉：$(\sqrt3-1)+(\sqrt5-\sqrt3)+\cdots+(\sqrt{37}-\sqrt{35})=\sqrt{37}-1$""", ans=r'$\sqrt{37}-1$')
P('J', 6, '計算 1', 'm4', r"若 $x=\dfrac{\sqrt5-\sqrt3}{\sqrt5+\sqrt3}$，$y=\dfrac{\sqrt5+\sqrt3}{\sqrt5-\sqrt3}$，則：\n(1) $x^2+y^2$ 之值為何？\n(2) $\frac yx+\frac xy$ 之值為何？", [], 0, r"""
(1) $x=\frac{(\sqrt5-\sqrt3)^2}{2}=4-\sqrt{15}$，$y=4+\sqrt{15}$
$x+y=8$，$xy=16-15=1$
$x^2+y^2=(x+y)^2-2xy=64-2=62$
(2) $\frac{y^2+x^2}{xy}=\frac{62}{1}=62$""", ans='(1) 62　(2) 62')
P('J', 6, '計算 2', 'm6', r"有一張長為 $(\sqrt8+\sqrt{27})$ 公分、寬為 $\sqrt2$ 公分的長方形紙張，啟佑欲將其裁切成邊長 $\sqrt2$ 公分的正方形。\n(1) 求啟佑最多可裁切得正方形紙張多少張？\n(2) 承 (1)，裁切後剩餘的紙張面積為多少平方公分？", [], 0, r"""
(1) 長 ÷ $\sqrt2$：$\frac{\sqrt8+\sqrt{27}}{\sqrt2}=\frac{4+3\sqrt6}{2}$
$7<3\sqrt6=\sqrt{54}<8$ → $5.5<\frac{4+3\sqrt6}{2}<6$ → 最多 5 張
(2) 剩餘 $=(\sqrt8+\sqrt{27}-5\sqrt2)\times\sqrt2=(3\sqrt3-3\sqrt2)\sqrt2=3\sqrt6-6$""", ans=r'(1) 5 張　(2) $3\sqrt6-6$ 平方公分')
P('J', 6, '計算 3', 'm5', r"正方形 $ABCD$ 與正方形 $CEFG$ 相鄰（$B$、$C$、$G$ 在同一直線上，$CEFG$ 在右邊、較大）。若正方形 $ABCD$ 的面積為 54，正方形 $CEFG$ 的面積為 96，則 $\triangle AEG$ 的面積為何？", [], 0, r"""
$\overline{AB}=\sqrt{54}=3\sqrt6$，$\overline{CG}=\sqrt{96}=4\sqrt6$
用「大圖形 − 不要的部分」：
梯形 $ABCE$ $=\frac{3\sqrt6\times(3\sqrt6+4\sqrt6)}{2}=63$；正方形 $CEFG=96$
$\triangle ABG=\frac12\times3\sqrt6\times7\sqrt6=63$；$\triangle EFG=\frac12\times4\sqrt6\times4\sqrt6=48$
$\triangle AEG=63+96-63-48=48$""", ans='$48$')
