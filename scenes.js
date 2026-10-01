/* 每一幕的角色与编排。build 摆好角色,返回 tick(t):t 是这一幕开演后的秒数,tick 每帧改角色的位置、角度、透明、变形与吸空。
   首页与 Zikaron 页每页一件东西,由插画撒成沙;首页第 7 页是一条河,工具与深入了解是面朝大海的海滩,Zikaron 的末页与词源是黎明时吉甲的十二块立石。 */
window.SAND = (function () {
  'use strict';
  var PT = window.PAINT, P = PT.api, C = PT.C;

  /* ───────── 舞台 ───────── */
  function stage(sc, V, small, image) {
    var list = [], seed = 1;
    var S = {
      V: V, isSmall: small, image: image,
      add: function (o) {
        var a = {
          paint: o.paint || null, box: o.box, parent: o.parent || null, z: o.z || 0,
          x: o.x || 0, y: o.y || 0, r: o.r || 0, sx: o.sx == null ? 1 : o.sx, sy: o.sy == null ? 1 : o.sy, a: o.a == null ? 1 : o.a, m: o.m || 0,
          vR: 0, vx: 0, vy: 0, flags: o.flags || 0, raw: o.raw || null, blur: o.blur, moving: !!o.moving, weight: o.weight || (o.moving ? 3.6 : 1.8), seed: seed++ * 7919
        };
        list.push(a); return a;
      },
      bg: function (paint, o) { o = o || {}; return S.add({ paint: paint, box: [V.X0 - 30, V.Y0 - 30, V.X1 + 30, V.Y1 + 30], z: o.z || 0, blur: o.blur == null ? 3.2 : o.blur, weight: 1 }); }
    };
    var tick = sc.build(S, P, V) || function () {};
    return { actors: list, tick: tick };
  }
  /* ───────── 首页:每一页一件东西,白底 ───────── */
  var HOME = [];

  // 插画撒成的沙:白底上的一件东西,离白纸越远的地方沙越多;取景按东西本身占的范围(sand.js 的 'O')
  function picture(o) {
    o = o || {};
    return function (S, P, V) {
      var im = S.image;
      S.bg(function (P) { P.g().drawImage(im, 0, 0, V.vw, V.vh); P.sandify({ sheen: true }); }, { blur: o.blur == null ? 2.2 : o.blur });
      return function () {};
    };
  }
  var PIC = { lay: 'O', vw: 1138, vh: 640, still: 1, dur: 2.2, atmo: true, shed: true, sheen: .32, ground: ['#fbfaf7', '#141312'] };
  function pic(o) { var s = {}; for (var k in PIC) s[k] = PIC[k]; for (k in o) s[k] = o[k]; return s; }
  // 每一幅都活着:一道光慢慢扫过亮处,风把表面的细沙一粒粒吹起、飘向字那边;脚下是一层沙床,空中飘着细尘(sand.js)
  // 首屏:一只锚,锚链每一节都不一样
  HOME.push(pic({ id: 'hero', cap: 'hero', img: 'ill/hero.jpg', glow: [1, .9, .7], sheen: .5, still: 6, dur: 2.6, sweep: { type: 'r', c: [.72, .62], spread: .75 }, build: picture() }));

  // 7:一条抽象的河,横贯全屏:从右上角屏外流进来,一个大 S 弯,从字的下方绕过,从左下角流出去。
  // 河身画在一条直带子上(横是顺流,竖是横过河面,中间深、两岸浅,顺流的长流线);结绳的三种颜色是河里三道淡淡的色流,只轻轻交织。
  // sand.js 把带子弯到 0 号角色给的河道上(六个点,屏幕比例),1 号角色给两头的宽、流速与水面的扰动;沙顺流一直淌,中间快两岸慢。
  var LANES = [
    { body: true, base: 0, wa: 0, wf: 0, ph: 0, hw: 1, spd: 1, w: 3.2 },
    { base: -.42, wa: .16, wf: .6, ph: 0, hw: .15, spd: 1.08, n: 625, w: .6, cols: ['#45706b', '#57807b'] },
    { base: .04, wa: .2, wf: .5, ph: 2.2, hw: .13, spd: 1.14, n: 535, w: .6, cols: ['#a3603f', '#955237'] },
    { base: .44, wa: .15, wf: .7, ph: 4.1, hw: .14, spd: 1.04, n: 535, w: .6, cols: ['#c49e5e', '#b28a48'] }
  ];
  var RIVER = { edge: '#9cc2c0', shallow: '#98c0bf', mid: '#5a959c', deep: '#3a7886', light: ['#c6ddd9', '#a8cac6'], dark: ['#76a9af', '#2e6b79', '#a2c7c5', '#4d8994'], bank: '#9d8b6d', glint: '#fff3d6', glints: 150 };
  // 带子首尾相接(sand.js 让沙沿它一路往前淌,x 与 x+1000 是同一处):每一笔跨过一头的,从另一头接着画完,整圈各处一样密,接缝看不出
  function loop(x, w, draw) { draw(x); if (x + w > 1000) draw(x - 1000); if (x - w < 0) draw(x + 1000); }
  function riverPaint(d) {
    return function (P) {
      var g = P.g(), k, x, y, L, c = d.pal || RIVER;
      function line(x, y, L, dy1, dy2, w, col, o) { loop(x, L, function (x0) { P.stroke([[x0, y], [x0 + L * .5, y + dy1], [x0 + L, y + dy2]], w, col, o); }); }
      if (d.body) {
        g.fillStyle = P.lg(0, -50, 0, 50, [[0, c.edge, 0], [.07, c.shallow, .5], [.28, c.mid, .74], [.5, c.deep, .82], [.72, c.mid, .74], [.93, c.shallow, .5], [1, c.edge, 0]]);
        g.fillRect(-20, -50, 1040, 100);
        // 顺流的长流线:两岸浅,河心深;离河心越远,浅色线越多,由深到浅一路渐变
        for (k = 0; k < 1700; k++) { y = (P.R() * 2 - 1) * 44; x = P.rnd(0, 1000); L = P.rnd(90, 340); var lt = Math.min(1, Math.max(0, (Math.abs(y) - 12) / 32)); lt = lt * lt * (3 - 2 * lt); line(x, y, L, P.rnd(-1.2, 1.2), P.rnd(-2, 2), P.rnd(.8, 2), P.vary(P.pick(P.R() < lt ? c.light : c.dark), .02), { a: P.rnd(.2, .5) }); }
        // 两岸一道浅浅的湿沙边
        [-1, 1].forEach(function (sg) { for (k = 0; k < 500; k++) { var yb = sg * P.rnd(45, 50), rx = P.rnd(3, 9), ry = P.rnd(.8, 1.5), ab = P.rnd(.2, .38); loop(P.rnd(0, 1000), rx, function (x0) { P.dab(x0, yb, rx, ry, 0, c.bank, ab); }); } });
        // 水面上的光:细而短
        for (k = 0; k < c.glints; k++) { x = P.rnd(0, 1000); y = P.rnd(-28, 28); L = P.rnd(6, 16); (function (y, L) { loop(x, L, function (x0) { P.stroke([[x0, y], [x0 + L, y]], P.rnd(.7, 1.2), c.glint, { a: .85, beh: 3 }); }); })(y, L); }
        return;
      }
      // 一道色流:只有顺流的长线,中间浓两边淡
      for (k = 0; k < d.n; k++) { y = (P.R() + P.R() - 1) * 42; x = P.rnd(0, 1000); L = P.rnd(120, 380); line(x, y, L, P.rnd(-1, 1), P.rnd(-1.5, 1.5), P.rnd(1, 2.4), P.vary(P.pick(d.cols), .02), { a: P.rnd(.25, .55) * (1 - Math.abs(y) / 46) }); }
    };
  }
  function riverScene() {
    return function (S, P, V) {
      var tall = V.tall;
      S.add({ raw: tall ? [1.3, .04, .86, .13, .62, .3, .46, .46, .18, .56, -.35, .63] : [1.2, .1, .86, .2, .68, .42, .56, .66, .3, .83, -.22, .91] });
      S.add({ raw: tall ? [.07, .12, .026, .003, 0, 0, 0, 0, 0, 0, 0, 0] : [.11, .21, .026, .004, 0, 0, 0, 0, 0, 0, 0, 0] });
      LANES.forEach(function (d, i) {
        S.add({ paint: riverPaint(d), box: [0, -54, 1000, 54], moving: true, weight: d.w, blur: .8, z: i, raw: [d.base, d.wa, d.wf, d.ph, d.hw, d.spd, 1, 0, 0, 0, i * .17, 64] });
      });
      return function () {};
    };
  }

  // 九页,每页一件东西;换页时沙整片扬起,按各页扫过的方向先后飞成下一件
  var SWEEP = { p1: { type: 'x', spread: .6 }, p2: { type: '-y', spread: .6 }, p3: { type: 'r', c: [.7, .3], spread: .5 }, p4: { type: 'x', spread: .6 }, p5: { type: '-x', spread: .6 },
    p6: { type: 'y', spread: .6 }, p7: { type: 'y', spread: .6 }, p8: { type: '-y', spread: .65 }, p9: { type: 'x', spread: .6 } };
  ['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7', 'p8', 'p9'].forEach(function (id) {
    if (id === 'p7') HOME.push(pic({ id: id, cap: id, lay: 'F', full: true, nobed: true, areaFrac: .15, ambient: false, shed: false, sheen: 0, glow: [1, .93, .76], still: 8, dur: 2.4, sweep: SWEEP[id], build: riverScene() }));
    else HOME.push(pic({ id: id, cap: id, img: 'ill/' + id + '.jpg', sweep: SWEEP[id], build: picture() }));
  });

  // 工具:面朝大海。海平线在屏幕中间偏下,上面是海,下面是沙滩;浪头一道道朝你推过来,浪边涌上沙滩又退回;
  // 右边的海平线上一轮浅浅的落日,半沉在海里,海面上从落日到脚下一条闪动的光路。上一页的工具卷散开,落成这一切。
  // 海画在一条直带子上:横是沿岸,竖是离浪边多远(0 是浪边的白沫,300 是海平线);sand.js 按透视把它贴在海平线与浪边之间
  function seaPaint(foam) {
    return function (P) {
      var g = P.g(), k, x, y, L;
      P.mark(P.box(-20, -4, 1020, 304), 7, true, 0, false);
      if (foam) {
        // 浪边:白沫靠海的一侧一道浪影,上面一条不齐的白沫花边;退下去的浪在水面留一张白沫网
        for (k = 0; k < 900; k++) { x = P.rnd(-20, 1020); y = P.rnd(14, 24); P.dab(x, y, P.rnd(3, 8), P.rnd(1, 2.2), 0, '#4a8288', P.rnd(.25, .45)); }
        for (k = 0; k < 2600; k++) { x = P.rnd(-20, 1020); y = Math.abs(P.R() + P.R() - 1) * 16; P.dab(x, y, P.rnd(2.5, 7), P.rnd(1, 2.4), P.rnd(-.25, .25), P.pick(['#fffdf7', '#fbf9f1', '#f1f5f1']), P.rnd(.75, 1)); }
        for (k = 0; k < 800; k++) { x = P.rnd(-20, 1020); y = P.rnd(20, 80); L = P.rnd(10, 40); P.stroke([[x, y], [x + L * .4, y + P.rnd(-4, 4)], [x + L, y + P.rnd(-2, 2)]], P.rnd(.8, 1.6), '#f8faf5', { a: P.rnd(.4, .85) * (1 - (y - 20) / 70) }); }
        return;
      }
      // 近处浅而绿,远处深而蓝,海平线上蒙一层暖雾
      g.fillStyle = P.lg(0, 0, 0, 300, [[0, '#8cc3bd', .7], [.12, '#5f9ea2', .8], [.4, '#3b7a88', .86], [.78, '#35657a', .8], [.93, '#8aa3aa', .55], [1, '#d9c3b0', .5]]);
      g.fillRect(-20, 0, 1040, 300);
      // 顺着海岸的细浪纹:近处粗、远处细;近处浅绿的纹往远处渐渐换成深蓝
      for (k = 0; k < 2600; k++) { y = Math.pow(P.R(), .8) * 292; x = P.rnd(-20, 1020); L = P.rnd(18, 110) * (1 - y / 400); var ft = Math.min(1, Math.max(0, (y - 25) / 75)); ft = ft * ft * (3 - 2 * ft); P.stroke([[x, y], [x + L * .5, y + P.rnd(-1.2, 1.2)], [x + L, y]], P.rnd(.7, 2.2) * (1 - y / 360), P.vary(P.pick(P.R() < ft ? ['#78a9b0', '#4a8a96', '#28596c', '#96bfc2'] : ['#cfe9e3', '#a2d0c8', '#7cb8b3']), .03), { a: P.rnd(.25, .55) }); }
      for (k = 0; k < 360; k++) { x = P.rnd(-20, 1020); y = P.rnd(24, 200); P.dab(x, y, P.rnd(2, 6), P.rnd(.7, 1.5), 0, '#eef4f0', P.rnd(.15, .4)); }
      // 海平线:一道细细的深色
      P.stroke([[-20, 296], [1020, 296]], 3, '#5b7580', { a: .55 });
    };
  }
  // 落日的光路:落日下方一条竖着的闪光,近处宽、远处窄,一闪一闪
  function glitterPaint(sx) {
    return function (P) {
      for (var k = 0; k < 900; k++) {
        var y = Math.pow(P.R(), 1.4) * 290, half = 12 + (300 - y) * .45, x = sx * 1000 + (P.R() + P.R() - 1) * half;
        P.stroke([[x, y], [x + P.rnd(4, 14) * (1 - y / 380), y]], P.rnd(.7, 1.8) * (1 - y / 360), P.pick(['#ffe6bf', '#ffd49c', '#f9c48a']), { a: P.rnd(.6, 1), beh: 3 });
      }
    };
  }
  // 落日与晚霞:画在屏幕比例坐标里(0–1000),圆要按屏幕宽高比压扁才是圆的
  function sunPaint(V, sx) {
    return function (P) {
      var g = P.g(), asp = V.asp, hy = V.hz * 1000, cx = sx * 1000, R = 52;
      g.save(); g.translate(cx, hy); g.scale(1 / asp, 1);
      g.fillStyle = P.rg(0, 0, 0, 320, [[0, '#f6cfa4', .62], [.22, '#f5d6b6', .34], [.6, '#f3e1cc', .1], [1, '#f3e3d0', 0]]);
      g.beginPath(); g.arc(0, 0, 320, Math.PI, 0); g.fill();
      g.beginPath(); g.rect(-60, -60, 120, 60); g.clip();
      g.fillStyle = P.rg(0, -8, 0, R, [[0, '#fbdcb2', 1], [.7, '#f4c08a', .92], [1, '#eeac72', .6]]);
      g.beginPath(); g.arc(0, 0, R, 0, 6.2832); g.fill();
      g.restore();
      // 海平线上几缕淡淡的晚霞
      for (var k = 0; k < 14; k++) { var y = hy - P.rnd(18, 150), x = cx + P.rnd(-260, 200) / asp * 1.6, L = P.rnd(60, 220); P.stroke([[x, y], [x + L * .5, y + P.rnd(-2, 2)], [x + L, y]], P.rnd(2, 5), P.pick(['#f1d2bb', '#ecc9b4', '#f4dccb']), { a: P.rnd(.15, .35) }); }
    };
  }
  // 沙滩:浪边以下,靠水一条湿沙(浪涌到的地方),往下是干沙,一道道风纹越近越疏;零星几颗石子和贝壳
  function sandPaint(V) {
    return function (P) {
      var g = P.g(), k, x, y, top = V.shore[0] * 1000 - 14, wet = (V.shore[0] + V.shore[1]) * 1000 + 16;
      g.fillStyle = P.lg(0, top, 0, 1010, [[0, '#a8906a', .8], [(wet - top) / (1010 - top), '#b09872', .72], [Math.min(1, (wet - top) / (1010 - top) + .08), '#d8c298', .6], [1, '#d0b788', .7]]);
      g.fillRect(-20, top, 1040, 1030 - top);
      for (k = 0; k < 60; k++) { y = wet + 10 + Math.pow(k / 60, 1.5) * (1000 - wet); var pts = [], ph = P.rnd(0, 6.28), amp = P.rnd(1.5, 4); for (x = -20; x <= 1020; x += 20) pts.push([x, y + Math.sin(x * .012 + ph) * amp]); P.stroke(pts, P.rnd(1, 2.2), P.pick(['#bfa272', '#b3966a', '#c9ae80']), { a: .3 }); P.stroke(pts.map(function (q) { return [q[0], q[1] + 2.5]; }), 1.2, '#efe2c8', { a: .3 }); }
      // 湿沙上映着天光的几道亮
      for (k = 0; k < 60; k++) { x = P.rnd(0, 1000); y = P.rnd(top + 8, wet); P.stroke([[x, y], [x + P.rnd(20, 70), y]], P.rnd(1, 2.2), '#e3d8c6', { a: P.rnd(.2, .45) }); }
      for (k = 0; k < 22; k++) { x = P.rnd(0, 1000); y = P.rnd(wet, wet + 90); P.stone(x, y, P.rnd(3, 7), P.rnd(2, 4.5), P.pick(['#9d8f80', '#8a7d70', '#b3a391', '#7d746c']), {}); }
      for (k = 0; k < 12; k++) { x = P.rnd(0, 1000); y = P.rnd(wet, wet + 120); P.fill(P.ellP(x, y, P.rnd(3, 6), P.rnd(2, 3.5), P.rnd(-.6, .6), 10), P.pick(['#f3e7d6', '#ead3c2', '#f6efe4']), { a: .9 }); }
    };
  }
  function beachScene() {
    return function (S, P, V) {
      var sx = V.tall ? .7 : .74, scr = [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 32], sea = [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 16];
      S.add({ paint: sunPaint(V, sx), box: [-20, V.hz * 1000 - 360, 1020, V.hz * 1000 + 4], moving: true, weight: .5, blur: 1.2, z: 0, raw: scr });
      S.add({ paint: sandPaint(V), box: [-20, V.shore[0] * 1000 - 16, 1020, 1030], moving: true, weight: .85, blur: .9, z: 1, raw: scr });
      S.add({ paint: seaPaint(false), box: [-20, -4, 1020, 304], moving: true, weight: 1.1, blur: .8, z: 2, raw: sea });
      S.add({ paint: glitterPaint(sx), box: [-20, -4, 1020, 304], moving: true, weight: 2.2, blur: .5, z: 3, raw: sea });
      S.add({ paint: seaPaint(true), box: [-20, -4, 1020, 110], moving: true, weight: 2.4, blur: .6, z: 4, raw: sea });
      return function () {};
    };
  }
  // 工具与深入了解是同一片海滩(world 相同):从一幕滚到另一幕,沙不动、浪照常涌,只换上面的字和卡片
  function beach(o) { var b = { lay: 'F', world: 'beach', atmo: true, beach: true, bed: [.5, .54], areaFrac: .62, glow: [1, .9, .74], ground: ['#fbfaf8', '#141312'], dur: 2.4, sync: true, sweep: { type: 'y', spread: .6 }, still: 4, build: beachScene() }; for (var k in o) b[k] = o[k]; return b; }
  HOME.push(beach({ id: 'tools', cap: 'tools' }));
  HOME.push(beach({ id: 'rest', cap: 'rest' }));

  /* ───────── Zikaron 页:首屏加三页,每页一件东西;末页与点开才出现的词源是吉甲的立石 ───────── */
  var ZIK = [];
  // 首屏 留证基础设施:十二块河石垒成的石堆;沙从最底下一块往上垒,一道淡光隔一阵从底层一路亮到顶层
  ZIK.push(pic({ id: 'zhero', cap: 'zhero', img: 'ill/z1.jpg', sheen: .45, sheenD: [0, 1.2], glow: [1, .93, .76], dur: 2.8, sweep: { type: '-y', spread: .85 }, build: picture() }));
  // 1 身份可信关联:皮绳上一枚青铜印戒,五枚材质各异的小牌压着同一个印纹;沙先在戒指上聚起,再沿绳子向两头长出小牌,戒面与蜡印上的光隔一阵扫过
  ZIK.push(pic({ id: 'zid', cap: 'zid', img: 'ill/z4.jpg', sheen: .45, glow: [1, .92, .74], dur: 2.6, sweep: { type: 'r', c: [.71, .54], spread: .7 }, build: picture() }));
  // 2 存证与验证:封好的包裹,蜡印和铜牌上的光隔一阵闪过
  ZIK.push(pic({ id: 'z3', cap: 'z3', img: 'ill/z3.jpg', sheen: .4, sweep: { type: 'r', c: [.7, .5], spread: .6 }, build: picture() }));
  // 3 创作与授权:错开的一叠手稿,从最潦草的一张凝结到完成的一张
  ZIK.push(pic({ id: 'z2', cap: 'z2', img: 'ill/z2.jpg', dur: 2.6, sweep: { type: 'x', spread: .8 }, build: picture() }));

  /* ───────── Zikaron 页末:吉甲的十二块立石 ───────── */
  // 约书亚记 4:20:从约旦河中取来的十二块石头,约书亚立在吉甲。天刚亮,面朝东方:天边一道平平的摩押高原,太阳刚从山上露出来;
  // 约旦河在山脚是一线银光,河谷里卧着晨雾;原野空旷,十二块石头围成一圈立在原上,背着光,朝着太阳的边上一道暖光;
  // 长长的影子朝人这边铺开,两边都指向天边的太阳。全是屏幕比例坐标(0–1000),横向的宽按宽高比换算,圆与石头才不走形
  function lcg(a) { return function () { a = (Math.imul(a, 1664525) + 1013904223) >>> 0; return a / 4294967296; }; }
  function sm(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }
  function gilgal(V) {
    var t = V.tall, base = V.hz * 1000 + (t ? 40 : 0), G = { base: base, asp: V.asp, tall: t };
    G.sun = [t ? 790 : 838, 0, t ? 14 : 17];
    G.ring = t ? [480, base + 62, 290, 28] : [590, base + 72, 205, 35];
    G.sun[1] = moab(G, G.sun[0], 0) - G.sun[2] * .62;
    G.stones = ringStones(G);
    return G;
  }
  // 摩押高原:远看是天边一道大体平的山,右边略高;坡上一道道沟;前面一层低矮的山脚
  function moab(G, x, near) {
    var B = G.base;
    if (near) return B - (8 + 9 * P.fbm(x * .009 + 4.2) + 3.5 * P.fbm(x * .031 + 1.1));
    var u = x / 1000;
    return B - (28 + 7 * P.fbm(x * .0028 + 2.3) + 3 * P.fbm(x * .012 + 8.8) + 1.4 * P.fbm(x * .05 + 3) + 12 * sm((u - .12) / .7) + 11 * Math.exp(-Math.pow((u - .6) / .09, 2)) - 7 * Math.exp(-Math.pow((u - .36) / .035, 2)) - 5 * Math.exp(-Math.pow((u - .9) / .03, 2)));
  }
  // 十二块石头:围成一圈,近大远小,每块露出天边的那一截一样;形状各不相同:斜顶的石板、细高的石柱、宽而矮的石块、顶上断过的一块
  function ringStones(G) {
    var r = lcg(12), out = [], R = G.ring;
    for (var i = 0; i < 12; i++) {
      var a = -1.15 + i / 12 * 6.2832 + (r() - .5) * .2, x = R[0] + Math.cos(a) * R[2] * (1 + (r() - .5) * .1), y = R[1] + Math.sin(a) * R[3] * (1 + (r() - .5) * .12);
      var ty = i === 7 ? 3 : r() < .3 ? 1 : r() < .45 ? 2 : 0, k = ty === 1 ? .2 + .07 * r() : ty === 2 ? .46 + .1 * r() : ty === 3 ? .34 : .3 + .1 * r();
      var h = (y - G.base) / .66 * (ty === 2 ? .72 : ty === 3 ? .6 : .88 + .26 * r()), w = h * k / G.asp;
      out.push({ x: x, y: y, h: h, w: w, ty: ty, lean: (r() - .5) * .06, top: r(), slope: (r() - .5), seed: i * 3.7 + 1, near: (Math.sin(a) + 1) / 2 });
    }
    out.sort(function (p, q) { return p.y - q.y; });
    out.forEach(function (st) { outline(st, G.asp); });
    return out;
  }
  // 一块石头的轮廓:左边从下往上、顶上一道不齐的脊、右边从上往下;底宽上收,两边微微鼓,细处有风化的缺口
  function outline(st, asp) {
    var x = st.x, y = st.y, h = st.h, hw = st.w / 2, ty = st.ty, ln = st.lean * h / asp, k, t, u, L = [], Rr = [], top = [];
    var taper = ty === 1 ? .86 : ty === 2 ? .84 : .74, sl = st.slope * (ty === 2 ? .12 : .26) * h, sh = h * (ty === 2 ? .86 : .92);
    var hL = sh + Math.min(0, sl), hR = sh - Math.max(0, sl);
    function wob(t, s) { return 1 + .045 * Math.sin(t * 5.3 + st.seed * s) + .02 * Math.sin(t * 17 + st.seed * 2 * s); }
    for (k = 0; k <= 10; k++) { t = k / 10; L.push([x - hw * (1 - (1 - taper) * t) * wob(t, 1) + ln * t, y - hL * t]); }
    for (k = 0; k <= 10; k++) { t = k / 10; Rr.push([x + hw * (1 - (1 - taper) * t) * wob(t, 1.7) + ln * t, y - hR * t]); }
    var a = L[10], b = Rr[10];
    for (k = 1; k < 10; k++) {
      u = k / 10;
      var crest = Math.sin(u * Math.PI) * h * (ty === 3 ? .02 : ty === 1 ? .1 : .05 + .04 * st.top), jag = h * (ty === 3 ? .045 : .012) * Math.sin(u * 13 + st.seed * 3);
      top.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - crest - jag]);
    }
    st.L = L; st.R = Rr; st.top = top; st.pts = L.concat(top, Rr.slice().reverse());
  }
  function gSky(G) {
    return function (P) {
      var g = P.g(), B = G.base, sx = G.sun[0], sy = G.sun[1], k;
      // 天:高处是白纸,留给字与卡片;天边一带越近越暖
      g.fillStyle = P.lg(0, B - 250, 0, B + 8, [[0, '#f3e6da', 0], [.4, '#f4d9c2', .22], [.72, '#f3cba8', .52], [.9, '#f0bd93', .72], [1, '#ecb286', .82]]);
      g.fillRect(-20, B - 250, 1040, 258);
      // 太阳四周一大团晨光,贴着天边往两边铺开
      g.save(); g.translate(sx, sy); g.scale(1 / G.asp, 1);
      g.fillStyle = P.rg(0, 0, 0, 520, [[0, '#f4b878', .9], [.07, '#f5c38c', .7], [.2, '#f5d2ac', .32], [.5, '#f2e0d0', .07], [1, '#f2e7de', 0]]); g.fillRect(-540, -540, 1080, 1080);
      g.scale(1, .15); g.fillStyle = P.rg(0, 0, 0, 1000, [[0, '#f1b37a', .72], [.35, '#f3c79c', .32], [1, '#f3dfcc', 0]]); g.beginPath(); g.arc(0, 0, 900, 0, 6.2832); g.fill();
      g.restore();
      // 贴着天边的几道层云,底下被晨光照亮,离太阳越近越亮
      for (k = 0; k < 24; k++) {
        var y = B - 34 - 150 * Math.pow(P.R(), 1.5), x0 = P.rnd(300, 1000), Lw = P.rnd(60, 260) * (1.2 - (B - y) / 400), ns = Math.max(0, 1 - Math.abs(x0 + Lw / 2 - sx) / 420);
        P.stroke([[x0, y], [x0 + Lw * .5, y + P.rnd(-1, 1)], [x0 + Lw, y + P.rnd(-.8, .8)]], P.rnd(.8, 2.2), P.mix('#dccbd3', '#f1bd88', ns * ns), { a: P.rnd(.12, .3) * (.5 + .5 * ns) });
        if (ns > .3) P.stroke([[x0 + Lw * .1, y + 1.2], [x0 + Lw * .9, y + 1.4]], .8, '#f2bb7e', { a: .45 * ns });
      }
    };
  }
  // 太阳:刚从山上露出来,山后那一截不画;单独一层,沙聚得密,才是一轮亮的日头
  function gSun(G) {
    return function (P) {
      var g = P.g(), sx = G.sun[0], sy = G.sun[1], R = G.sun[2], x;
      g.save(); g.beginPath(); g.moveTo(-20, -20); g.lineTo(1020, -20); for (x = 1020; x >= -20; x -= 4) g.lineTo(x, moab(G, x, 0) + .5); g.closePath(); g.clip();
      g.translate(sx, sy); g.scale(1 / G.asp, 1);
      g.fillStyle = P.rg(0, 0, R * .9, R * 2.2, [[0, '#f5c182', .7], [.5, '#f6c890', .28], [1, '#f6cf9e', 0]]); g.beginPath(); g.arc(0, 0, R * 2.2, 0, 6.2832); g.fill();
      g.fillStyle = P.rg(0, -R * .15, R * .05, R, [[0, '#fbe6c0', 1], [.55, '#f8d49c', 1], [.85, '#f4bd79', 1], [1, '#efa866', .9]]); g.beginPath(); g.arc(0, 0, R, 0, 6.2832); g.fill();
      g.restore();
    };
  }
  // 远山:高原顶上一道亮边(近太阳处最亮);坡上一道道沟,背光的一面淡紫;前面一层低矮的山脚,底下化进河谷的雾
  function gHills(G) {
    return function (P) {
      var g = P.g(), B = G.base, sx = G.sun[0], x, k, far = [], near = [];
      for (x = -20; x <= 1020; x += 3) { far.push([x, moab(G, x, 0)]); near.push([x, moab(G, x, 1)]); }
      P.fill(far.concat([[1020, B + 10], [-20, B + 10]]), P.lg(0, B - 80, 0, B + 10, [[0, '#a69bbd', .8], [.5, '#b7abc6', .7], [.85, '#d3c8d0', .45], [1, '#e4d9d6', .3]]), { smooth: false });
      g.save(); P.trace(g, far.concat([[1020, B + 10], [-20, B + 10]]), true, false); g.clip();
      for (k = 0; k < 260; k++) {
        x = P.rnd(-10, 1010); var tp = moab(G, x, 0), d = (B - tp) * P.rnd(.25, .9), sl = P.rnd(-.5, .5);
        P.stroke([[x, tp + 1], [x + sl * d * .3, tp + d * .5], [x + sl * d * .5, tp + d]], P.rnd(.6, 2.4), P.R() < .6 ? '#9589ab' : '#d8cdd6', { a: P.rnd(.12, .3) });
      }
      g.fillStyle = P.lg(0, B - 20, 0, B + 10, [[0, '#ece4e2', 0], [1, '#ece4e2', .55]]); g.fillRect(-20, B - 20, 1040, 30);
      g.restore();
      for (x = sx - 240; x < sx + 240; x += 2) { var f = Math.max(0, 1 - Math.abs(x - sx) / 240); P.stroke([[x, moab(G, x, 0) + .6], [x + 2, moab(G, x + 2, 0) + .6]], .9 + 1.6 * f, '#f3bb7c', { a: .9 * f * f, beh: f > .5 ? 6 : 0 }); }
      P.fill(near.concat([[1020, B + 12], [-20, B + 12]]), P.lg(0, B - 30, 0, B + 12, [[0, '#a79aa8', .5], [.6, '#bcb0b8', .4], [1, '#dcd0cb', .22]]), { smooth: false });
    };
  }
  // 河谷:山脚下卧着一层晨雾;约旦河边的密林远看是一道灰绿;河是一线银光,近太阳的一段最亮,一闪一闪
  function gValley(G) {
    return function (P) {
      var B = G.base, sx = G.sun[0], k, x, y, L, pts = [];
      function ry(x) { return B + 11 + 2.2 * Math.sin(x * .011 + .7) + 1.4 * Math.sin(x * .027 + 2.1); }
      for (x = -20; x <= 1020; x += 5) pts.push([x, ry(x)]);
      P.stroke(pts.map(function (q) { return [q[0], q[1] - 2.3]; }), 3, '#8f937c', { a: .34 });
      P.stroke(pts.map(function (q) { return [q[0], q[1] + 2.4]; }), 2.2, '#aaa893', { a: .18 });
      for (x = -20; x < 1020; x += 4) { var ns = Math.max(0, 1 - Math.abs(x - sx) / 300); P.stroke([[x, ry(x)], [x + 4, ry(x + 4)]], 1.1 + 1 * ns, P.mix('#9cafba', '#eeb674', ns), { a: .58 + .4 * ns }); }
      for (k = 0; k < 120; k++) { x = P.rnd(0, 1000); var n2 = Math.max(0, 1 - Math.abs(x - sx) / 340); if (P.R() > .18 + n2) continue; P.stroke([[x, ry(x)], [x + P.rnd(3, 8), ry(x) + .2]], P.rnd(.6, 1.1), '#f4c688', { a: P.rnd(.6, 1), beh: 3 }); }
      for (k = 0; k < 150; k++) { y = B + P.rnd(-6, 24); x = P.rnd(-60, 1000); L = P.rnd(80, 320); P.stroke([[x, y], [x + L * .5, y + P.rnd(-1, 1)], [x + L, y]], P.rnd(2, 6), '#f6f0e9', { a: P.rnd(.06, .16), beh: 5 }); }
    };
  }
  // 细草:一丛细长的草茎,几乎直立,微微弯;横向的散开按宽高比收拢,不会摊成一个叉
  function blades(P, x, y, sc, n, cols, asp, beh) {
    for (var k = 0; k < n; k++) {
      var h = (3 + 22 * sc) * P.rnd(.5, 1), bx = x + P.rnd(-2.4, 2.4) * (.4 + sc) / asp, lean = P.rnd(-.16, .2) * h / asp, bend = P.rnd(-.08, .08) * h / asp;
      P.stroke([[bx, y], [bx + lean * .35 + bend, y - h * .55], [bx + lean, y - h]], P.rnd(.35, .7) * (.45 + sc), P.pick(cols), { a: P.rnd(.35, .75), beh: beh });
    }
  }
  // 原野:远处浅而雾,近处暖而实;太阳底下的一片地被晨光照亮;细横纹远密近疏;几道低缓的起伏;
  // 零星的碎石与细草;一条踩出来的小路弯向石圈
  function gPlain(G) {
    return function (P) {
      var g = P.g(), B = G.base, sx = G.sun[0], k, x, y;
      g.fillStyle = P.lg(0, B, 0, 1010, [[0, '#e6d6bd', .52], [.12, '#dac6a6', .63], [.5, '#ccb58e', .75], [1, '#b69e77', .85]]);
      g.fillRect(-20, B, 1040, 1030 - B);
      g.save(); g.translate(sx, B + 4); g.scale(1 / G.asp, .18);
      g.fillStyle = P.rg(0, 0, 0, 1200, [[0, '#f3cf9f', .5], [.25, '#f2d7b3', .2], [1, '#f0dcc4', 0]]); g.beginPath(); g.arc(0, 0, 1200, 0, 6.2832); g.fill(); g.restore();
      for (k = 0; k < 3800; k++) {
        var r = Math.pow(P.R(), 1.6), sc = .12 + .88 * r; y = B + 5 + r * (1000 - B); x = P.rnd(-20, 1020);
        P.stroke([[x, y], [x + P.rnd(6, 30) * sc, y + P.rnd(-.5, .5)]], P.rnd(.4, 1.2) * (.4 + sc), P.vary(P.pick(['#bda982', '#ad9d75', '#cab890', '#a2966f', '#d9caa6']), .03), { a: P.rnd(.14, .36) });
      }
      for (k = 0; k < 22; k++) {
        var r3 = Math.pow(P.R(), 1.2), y3 = B + 24 + r3 * (1000 - B), w3 = 60 + 260 * r3, x3 = P.rnd(-100, 1100);
        g.save(); g.translate(x3, y3); g.scale(1 / G.asp, .11);
        g.fillStyle = P.rg(0, -w3 * .3, 0, w3, [[0, '#eadcc0', .26], [1, '#eadcc0', 0]]); g.beginPath(); g.arc(0, 0, w3, 0, 6.2832); g.fill();
        g.fillStyle = P.rg(0, w3 * .35, 0, w3, [[0, '#a3916b', .2], [1, '#a3916b', 0]]); g.beginPath(); g.arc(0, 0, w3, 0, 6.2832); g.fill(); g.restore();
      }
      // 背着光,近处的地暗一些,两角更暗
      g.fillStyle = P.lg(0, B + (1000 - B) * .45, 0, 1010, [[0, '#9d8b69', 0], [1, '#9d8b69', .3]]); g.fillRect(-20, B + (1000 - B) * .45, 1040, 600);
      // 小路:从脚下弯向石圈的前沿,越近越宽,颜色比两边浅一点
      var R = G.ring, a0 = [G.tall ? 250 : 300, 1030], a1 = [R[0] - R[2] * .1, R[1] + R[3] + 3];
      for (k = 0; k < 1100; k++) {
        var u = Math.pow(P.R(), .8), px = a0[0] + (a1[0] - a0[0]) * (1 - Math.pow(1 - u, 1.7)) + 36 * Math.sin(u * 3.1) * (1 - u), py = a0[1] + (a1[1] - a0[1]) * u, wd = (1 - u) * 24 + 2.5;
        P.stroke([[px + P.rnd(-1, 1) * wd / G.asp, py], [px + P.rnd(-1, 1) * wd / G.asp + P.rnd(4, 14) * (1 - u * .7), py + P.rnd(-.4, .4)]], P.rnd(.5, 1.3) * (1.2 - u), P.pick(['#c4ad86', '#bba47d', '#cbb690']), { a: P.rnd(.12, .26) });
      }
      // 碎石:原上零星几块,低而圆,背光,各拖一道短影
      for (k = 0; k < 16; k++) {
        var r4 = Math.pow(P.R(), 1.3), y4 = B + 30 + r4 * (1000 - B - 30), s4 = .8 + 5 * r4, x4 = P.rnd(0, 1000), t4 = 2.2 + r4;
        P.fill([[x4 - s4 / G.asp, y4], [x4 + s4 / G.asp, y4], [sx + (x4 + s4 / G.asp - sx) * t4, B + (y4 - B) * t4], [sx + (x4 - s4 / G.asp - sx) * t4, B + (y4 - B) * t4]], P.lg(0, y4, 0, B + (y4 - B) * t4, [[0, '#7f7988', .2], [1, '#7f7988', 0]]), { smooth: false });
        P.fill(P.ellP(x4, y4 - s4 * .35, s4 * 1.1 / G.asp, s4 * .55, P.rnd(-.2, .2), 14), P.mix('#8f877e', '#bdb2a4', 1 - r4), { a: .85 });
        P.stroke([[x4 - s4 * .3 / G.asp, y4 - s4 * .85], [x4 + s4 * .8 / G.asp, y4 - s4 * .6]], .6 + s4 * .12, '#f6dcb2', { a: .6 });
      }
      var GR = ['#a39a6a', '#b3a676', '#8e8a5e', '#9c9068', '#b7a87c', '#c4b58a'];
      for (k = 0; k < 170; k++) { var r2 = Math.pow(P.R(), 1.1), sc2 = .06 + .6 * r2; blades(P, P.rnd(0, 1000), B + 14 + r2 * (1000 - B), sc2, 4 + Math.round(9 * sc2), GR, G.asp, 4); }
    };
  }
  // 影子:从石头脚下朝人这边铺开,两条边都指向天边的太阳脚下;软、淡,越远越淡,半路就化进地里;石头脚下一小块压暗
  function gShadows(G) {
    return function (P) {
      var g = P.g(), B = G.base, fx = G.sun[0];
      G.stones.forEach(function (st) {
        var y0 = st.y, xl = st.x - st.w * .5, xr = st.x + st.w * .5, end = y0 + st.h * (.5 + .3 * st.near), t = (end - B) / (y0 - B);
        var el = fx + (xl - fx) * t, er = fx + (xr - fx) * t;
        P.fill([[xl, y0], [xr, y0], [er, end], [el, end]], P.lg(0, y0, 0, end, [[0, '#686279', .4], [.3, '#716b83', .24], [.7, '#7c768c', .08], [1, '#8a8496', 0]]), { smooth: false });
        g.save(); g.translate(st.x, y0 + 1); g.scale(1 / G.asp, .24);
        var rr = st.w * G.asp * .9; g.fillStyle = P.rg(0, 0, 0, rr, [[0, '#5d5866', .38], [1, '#5d5866', 0]]); g.beginPath(); g.arc(0, 0, rr, 0, 6.2832); g.fill(); g.restore();
      });
    };
  }
  // 一块立石:背着光。朝太阳的一侧受一点侧光、偏暖,另一侧偏冷偏暗,底下更暗,远的蒙一层天光;
  // 石灰岩的几道层理、一道道风化的细纹、细小的坑与极淡的地衣;朝太阳的边与顶上一线亮(beh 6,一道光隔一阵扫过);脚下几丛细草
  function drawStone(P, G, st) {
    var g = P.g(), x = st.x, y = st.y, h = st.h, hw = st.w / 2, k, sunR = x < G.sun[0], haze = (1 - st.near) * .34;
    var pal = st.pal || ['#d2ad7d', '#857e7a', '#625d5c'], lit = P.mix(pal[0], '#dccfc2', haze), mid = P.mix(pal[1], '#cdc5c1', haze), dk = P.mix(pal[2], '#c3bbb9', haze);
    var xs = sunR ? x + hw : x - hw, xo = sunR ? x - hw : x + hw;
    P.fill(st.pts, P.lg(xs, 0, xo, 0, [[0, lit, 1], [.12, P.mix(lit, mid, .55), 1], [.45, mid, 1], [1, dk, 1]]), { a: .96 });
    g.save(); P.trace(g, st.pts, true, true); g.clip();
    g.fillStyle = P.lg(0, y - h, 0, y, [[0, '#b9b8c2', .16], [.35, '#b9b8c2', 0], [.75, '#5a544f', 0], [1, '#5a544f', .4]]); g.fillRect(x - hw * 2, y - h * 1.2, hw * 4, h * 1.3);
    var area = st.w * G.asp * h;
    for (k = 0; k < 3 + Math.round(h / 30); k++) { var yy = y - h * P.rnd(.08, .85), tl = P.rnd(-.06, .06) * h; P.stroke([[x - hw * 1.1, yy + tl], [x, yy + P.rnd(-1, 1)], [x + hw * 1.1, yy - tl]], P.rnd(.5, 1.1), P.pick(['#6a6461', '#b4aa9c']), { a: P.rnd(.1, .2) }); }
    for (k = 0; k < Math.round(area * .35); k++) {
      var fx = x + P.rnd(-hw, hw), fy = y - P.rnd(0, h), Lk = P.rnd(2, 9) * (h / 110);
      P.stroke([[fx, fy], [fx + P.rnd(-.2, .2) * Lk / G.asp, fy - Lk]], P.rnd(.35, .8) * (.5 + st.near * .5), P.pick(P.R() < .6 ? ['#6c6663', '#625c5a', '#77706b'] : ['#b3aa9e', '#a59c92', '#c0b6a8']), { a: P.rnd(.08, .22) });
    }
    for (k = 0; k < Math.round(area * .03); k++) P.dab(x + P.rnd(-hw, hw), y - P.rnd(h * .05, h * .9), P.rnd(.4, 1.2) / G.asp, P.rnd(.4, 1), 0, '#5d5753', P.rnd(.15, .35));
    for (k = 0; k < Math.round(area * .012); k++) P.dab(x + P.rnd(-hw, hw) * .8, y - h * P.rnd(.55, .92), P.rnd(.8, 2.2) / G.asp, P.rnd(.5, 1.3), 0, P.pick(['#bdbba8', '#c3bfa9', '#b2b09a']), P.rnd(.14, .3));
    g.restore();
    // 一线亮:朝太阳的边从下往上越来越亮,接着沿顶上走到另一头变淡
    var side = sunR ? st.R : st.L, crest = sunR ? st.top.slice().reverse() : st.top, lw = (1 + 1.1 * st.near) * (h / 150 + .6), nx = sunR ? -.3 : .3, m = side.length;
    for (k = 2; k < m - 1; k++) { var f = (k - 2) / (m - 3); P.stroke([side[k], side[k + 1]], lw, '#f2c68c', { a: .3 + .68 * f, beh: 6 }); }
    var ct = [side[m - 1]].concat(crest);
    for (k = 0; k < ct.length - 1; k++) { var f2 = 1 - k / (ct.length - 1); P.stroke([ct[k], ct[k + 1]], lw * (.55 + .45 * f2), '#f4cd98', { a: .35 + .6 * f2, beh: 6 }); }
    P.stroke(side.slice(3).map(function (q) { return [q[0] + nx * lw * 1.6 / G.asp, q[1]]; }), lw * 2.6, '#e8b97e', { a: .18 });
    for (k = 0; k < 3 + Math.round(5 * st.near); k++) blades(P, x + P.rnd(-1.2, 1.2) * hw, y + P.rnd(-.5, 1.5), .1 + .22 * st.near, 5, ['#8e8a5e', '#a39a6a', '#7b7d56', '#b3a676'], G.asp, 4);
  }
  function gStones(G) { return function (P) { G.stones.forEach(function (st) { drawStone(P, G, st); }); }; }
  // 石头脚下与原上的一层薄雾:长而淡,慢慢漂(beh 5)
  function gMist(G) {
    return function (P) {
      var B = G.base, R = G.ring, k, x, y, L;
      for (k = 0; k < 110; k++) { y = R[1] + R[3] * P.rnd(-1.4, 1.3); x = R[0] - R[2] * 1.9 + P.rnd(0, R[2] * 3.8); L = P.rnd(40, 170); P.stroke([[x, y], [x + L * .5, y + P.rnd(-.6, .6)], [x + L, y]], P.rnd(1.6, 4.2), '#f7f2eb', { a: P.rnd(.07, .18), beh: 5 }); }
      for (k = 0; k < 80; k++) { y = B + 24 + P.rnd(0, 60); x = P.rnd(-40, 1000); L = P.rnd(90, 280); P.stroke([[x, y], [x + L * .5, y + P.rnd(-.8, .8)], [x + L, y]], P.rnd(2, 5), '#f6f0e8', { a: P.rnd(.05, .14), beh: 5 }); }
    };
  }
  // 近处:几丛高一些的干草,随风轻摆
  function gNear(G) {
    return function (P) {
      var B = G.base, k;
      for (k = 0; k < 46; k++) { var r = .72 + .28 * P.R(), y = B + r * (1000 - B) + 24; blades(P, P.rnd(-10, 1010), y, .55 + .5 * P.R(), 9 + Math.round(12 * P.R()), ['#9c9068', '#b3a676', '#8e8a5e', '#c2b385', '#7f7a55', '#d0c197'], G.asp, 4); }
    };
  }
  function gilgalScene() {
    return function (S, P, V) {
      var G = gilgal(V), B = G.base, scr = [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 32], R = G.ring, st0 = G.stones.reduce(function (m, s) { return Math.min(m, s.y - s.h * 1.05); }, B);
      S.add({ paint: gSky(G), box: [-20, B - 480, 1020, B + 12], moving: true, weight: .4, blur: 1.4, z: 0, raw: scr });
      S.add({ paint: gSun(G), box: [G.sun[0] - G.sun[2] * 2.4 / G.asp, G.sun[1] - G.sun[2] * 2.4, G.sun[0] + G.sun[2] * 2.4 / G.asp, G.sun[1] + G.sun[2] * 2.4], moving: true, weight: 5, blur: .5, z: .5, raw: scr });
      S.add({ paint: gHills(G), box: [-20, B - 80, 1020, B + 14], moving: true, weight: .9, blur: .8, z: 1, raw: scr });
      S.add({ paint: gPlain(G), box: [-20, B - 4, 1020, 1030], moving: true, weight: .75, blur: .8, z: 2, raw: scr });
      S.add({ paint: gValley(G), box: [-60, B - 8, 1020, B + 32], moving: true, weight: 1.5, blur: .5, z: 3, raw: scr });
      S.add({ paint: gShadows(G), box: [-20, R[1] - R[3] * 1.3, 1020, 1040], moving: true, weight: .7, blur: 2, z: 4, raw: scr });
      S.add({ paint: gStones(G), box: [R[0] - R[2] * 1.3, st0 - 8, R[0] + R[2] * 1.3, R[1] + R[3] * 1.3 + 12], moving: true, weight: 2.2, blur: .4, z: 5, raw: scr });
      S.add({ paint: gMist(G), box: [-40, B + 10, 1020, R[1] + R[3] * 2 + 10], moving: true, weight: .3, blur: 2, z: 6, raw: scr });
      S.add({ paint: gNear(G), box: [-20, B + (1000 - B) * .6, 1020, 1030], moving: true, weight: .9, blur: .5, z: 7, raw: scr });
      return function () {};
    };
  }
  // 末页与词源是同一幅画:末页的三张卡片随沙一起出来,词源的经文先出来、画随后成形
  function gilgalAt(o) { var g = { lay: 'F', full: true, atmo: true, ambient: true, nobed: true, shed: false, sheen: .34, sheenD: [1.3, -.25], res: 1.6, fine: 1.45, areaFrac: .66, glow: [1, .9, .72], ground: ['#fbfaf6', '#141311'], dur: 2.8, sweep: { type: 'r', c: [.63, .72], spread: .7 }, still: 6, build: gilgalScene() }; for (var k in o) g[k] = o[k]; return g; }
  ZIK.push(gilgalAt({ id: 'zend', cap: 'zend', sync: true }));
  // 词源:不随滚动,点开才演
  ZIK.push(gilgalAt({ id: 'etym', cap: 'etym' }));

  /* ───────── Galeed 页:首屏加五页,每页一件东西;末页与词源是基列山地上的石堆与立柱 ───────── */
  var GAL = [];
  // 首屏 契约基础设施:一根立石旁堆着一堆粗粝的野石;沙从底下往上堆起,最后立起柱子
  GAL.push(pic({ id: 'ghero', cap: 'ghero', img: 'ill/g0.jpg', sheen: .4, glow: [1, .92, .74], dur: 2.8, sweep: { type: '-y', spread: .8 }, build: picture() }));
  // 1 判官与账本:翻开的账本与羽毛笔;沙像字一样从左往右写过去
  GAL.push(pic({ id: 'g1', cap: 'g1', img: 'ill/g1.jpg', dur: 2.6, sweep: { type: 'x', spread: .8 }, build: picture() }));
  // 2 行会与担保:垂着许多蜡印的特许状;沙从上往下,一枚枚蜡印最后落定
  GAL.push(pic({ id: 'g2', cap: 'g2', img: 'ill/g2.jpg', sheen: .35, sweep: { type: 'y', spread: .7 }, build: picture() }));
  // 3 场所与执行:带几格抽屉的青铜匣;沙从拉开的那格抽屉向外聚起
  GAL.push(pic({ id: 'g3', cap: 'g3', img: 'ill/g3.jpg', sheen: .45, sweep: { type: 'r', c: [.64, .47], spread: .6 }, build: picture() }));
  // 4 验证人与现场:提灯与铜通行牌;沙从灯火向外亮起
  GAL.push(pic({ id: 'g4', cap: 'g4', img: 'ill/g4.jpg', sheen: .4, glow: [1, .9, .7], sweep: { type: 'r', c: [.68, .59], spread: .6 }, build: picture() }));
  // 5 信任的复利:剖开的鹦鹉螺壳;沙从螺心一圈圈长出来
  GAL.push(pic({ id: 'g5', cap: 'g5', img: 'ill/g5.jpg', sheen: .45, sweep: { type: 'r', c: [.7, .55], spread: .75 }, build: picture() }));

  /* ───────── Galeed 页末:基列山地上的石堆与立柱 ───────── */
  // 创世记 31:44–54:雅各与拉班在基列山地立约,堆石为证,在石堆旁吃饭,在山上住了一夜。傍晚,面朝西:几道圆缓的山梁一层比一层淡,
  // 太阳落在最远那道山梁上;近处是起伏的丘陵,石堆在一座圆丘的顶上,背后立着一根柱子,背衬远山与落日,朝太阳的边上一线暖光,
  // 影子顺着坡朝人这边铺下来;两边山谷里各有一处黑羊毛帐篷的营地,各升起一缕炊烟;几棵橡树散在坡上。坐标同吉甲:屏幕比例(0–1000),横向按宽高比换算
  function gilead(V) {
    var t = V.tall, base = V.hz * 1000 + (t ? 40 : 0), G = { base: base, asp: V.asp, tall: t }, B = base;
    G.sun = [t ? 780 : 840, 0, t ? 15 : 19];
    G.sun[1] = gRidge(G, G.sun[0], 0) - G.sun[2] * .3;
    var hp = G.heap = t ? { x: 600, y: B - 2, w: 118, h: 50 } : { x: 655, y: B - 6, w: 104, h: 54 };
    var pl = G.pillar = { x: hp.x + hp.w * .2 / G.asp, y: hp.y - hp.h * .6, h: hp.h * 2.25, ty: 0, lean: .05, top: .7, slope: .4, seed: 7.3, near: .8, pal: ['#f1cd99', '#cbb08b', '#ab957f'] };
    pl.w = pl.h * .34 / G.asp; outline(pl, G.asp);
    // 地面:几层横贯画面的连绵丘陵,先远后近;kn 那一层在石堆处隆起一个圆顶,顶在石堆脚下
    // 背后一道道交错的山梁,一层比一层近、一层比一层暖;每道朝一边斜下去,与下一道交错成谷
    G.layers = [];
    var lr = lcg(808);
    for (var li = 0; li < 8; li++) { var lt = li / 7; G.layers.push({ y0: B - 6 + 190 * Math.pow(lt, 1.15), amp: 10 + 26 * lt, f: .0044 - .0017 * lt, sd: 3.1 + li * 5.7, side: li % 2 ? 1 : -1, xs: 220 + 560 * lr(), ws: 200 + 260 * lr(), spur: 22 + 52 * lt, rough: 1.2 + 2.4 * lt, t: lt * .66 }); }
    G.mid = G.layers[4];
    G.kn = { y0: B + 225, amp: 46, f: .0029, sd: 13.4, bx: hp.x, top: hp.y + 3, bw: t ? 600 : 540, rough: 2.2 };
    G.fore = { y0: 1045, amp: 170, f: .0024, sd: 19.9, rough: 4 };
    G.camps = (t ? [160, 870] : [300, 935]).map(function (x, i) { return [x, layerY(G, G.mid, x) + 6, 4 + i]; });
    G.oaks = (t ? [[60, 0, 190], [430, 1, 26], [800, 1, 22], [250, 1, 18]] : [[70, 0, 170], [470, 1, 24], [528, 1, 30], [880, 1, 22], [180, 1, 20], [395, 1, 16], [990, 1, 26]]).map(function (o) { var L = o[1] ? G.mid : G.fore; return [o[0], layerY(G, L, o[0]) + (o[1] ? 10 : 40), o[2]]; });
    return G;
  }
  // 一道起伏的顶线:顶在 crest,往两边落到 foot;顶上略平,两侧缓
  function layerY(G, L, x) {
    var y = L.y0 - L.amp * (P.fbm(x * L.f + L.sd) + .35 * P.fbm(x * L.f * 3.1 + L.sd * 2));
    if (L.tilt) y -= L.side * L.tilt * (x / 1000 - .5) * 2;
    if (L.spur) { var q = Math.max(0, Math.min(1, (x - L.xs) / L.ws * .5 + .5)), sq = q * q * (3 - 2 * q); y -= L.spur * (L.side < 0 ? 1 - sq : sq); }
    if (L.rough) y += L.rough * (P.fbm(x * .05 + L.sd) - .5) * 2 - L.amp * .22 * P.fbm(x * L.f * 6 + L.sd * 3);
    if (L.bx == null) return y;
    var d = (x - L.bx) * G.asp / L.bw, b = L.flat ? Math.exp(-Math.pow(d * d * (d < 0 ? .8 : 1.1), 2)) : Math.exp(-d * d * (d < 0 ? .8 : 1.1));
    return y * (1 - b) + L.top * b;
  }
  // 三道山梁:0 最远,1 中间,2 最近;圆缓的山顶,一道比一道低
  function gRidge(G, x, k) {
    var B = G.base;
    if (k === 0) return B - (30 + 22 * P.fbm(x * .0038 + 3.1) + 4 * P.fbm(x * .017 + 9) + 14 * Math.exp(-Math.pow((x / 1000 - .74) / .14, 2)) + 9 * Math.exp(-Math.pow((x / 1000 - .4) / .1, 2)));
    if (k === 1) return B - (16 + 20 * P.fbm(x * .005 + 11.3) + 3 * P.fbm(x * .021 + 2));
    return B - (4 + 13 * P.fbm(x * .0066 + 21.5) + 2 * P.fbm(x * .03 + 7));
  }
  // 天:高处是白纸,天边一带是暮色,越近越红;太阳四周一大团余晖,几道层云底下被照亮
  function glSky(G) {
    return function (P) {
      var g = P.g(), B = G.base, sx = G.sun[0], sy = G.sun[1], k;
      g.fillStyle = P.lg(0, B - 250, 0, B + 8, [[0, '#f2e5e0', 0], [.4, '#f3d6c8', .22], [.72, '#f1c1a6', .52], [.9, '#eda98c', .72], [1, '#e89b7e', .82]]);
      g.fillRect(-20, B - 250, 1040, 258);
      g.save(); g.translate(sx, sy); g.scale(1 / G.asp, 1);
      g.fillStyle = P.rg(0, 0, 0, 560, [[0, '#f0a066', .9], [.07, '#f2ad7c', .7], [.2, '#f3c39f', .32], [.5, '#f1d9cc', .07], [1, '#f2e4dd', 0]]); g.fillRect(-580, -580, 1160, 1160);
      g.scale(1, .15); g.fillStyle = P.rg(0, 0, 0, 1000, [[0, '#ee9f6e', .72], [.35, '#f1b993', .32], [1, '#f2d9cb', 0]]); g.beginPath(); g.arc(0, 0, 900, 0, 6.2832); g.fill();
      g.restore();
      for (k = 0; k < 26; k++) {
        var y = B - 30 - 150 * Math.pow(P.R(), 1.5), x0 = P.rnd(300, 1060) - 140, Lw = P.rnd(60, 280) * (1.2 - (B - y) / 400), ns = Math.max(0, 1 - Math.abs(x0 + Lw / 2 - sx) / 460);
        P.stroke([[x0, y], [x0 + Lw * .5, y + P.rnd(-1, 1)], [x0 + Lw, y + P.rnd(-.8, .8)]], P.rnd(.8, 2.2), P.mix('#d6c3d2', '#ee9e74', ns * ns), { a: P.rnd(.12, .3) * (.5 + .5 * ns) });
        if (ns > .3) P.stroke([[x0 + Lw * .1, y + 1.2], [x0 + Lw * .9, y + 1.4]], .8, '#f0a774', { a: .45 * ns });
      }
    };
  }
  // 太阳:一半落进最远那道山梁后面,山后那一截不画
  function glSun(G) {
    return function (P) {
      var g = P.g(), sx = G.sun[0], sy = G.sun[1], R = G.sun[2], x;
      g.save(); g.beginPath(); g.moveTo(-20, -20); g.lineTo(1020, -20); for (x = 1020; x >= -20; x -= 4) g.lineTo(x, gRidge(G, x, 0) + .5); g.closePath(); g.clip();
      g.translate(sx, sy); g.scale(1 / G.asp, 1);
      g.fillStyle = P.rg(0, 0, R * .9, R * 2.3, [[0, '#f2a46c', .7], [.5, '#f3b386', .28], [1, '#f4c4a0', 0]]); g.beginPath(); g.arc(0, 0, R * 2.3, 0, 6.2832); g.fill();
      g.fillStyle = P.rg(0, -R * .15, R * .05, R, [[0, '#fbe0b6', 1], [.55, '#f7c48e', 1], [.85, '#f2a56c', 1], [1, '#ec8f5c', .9]]); g.beginPath(); g.arc(0, 0, R, 0, 6.2832); g.fill();
      g.restore();
    };
  }
  // 山梁:远的淡紫,近的深而暖;每道山顶近太阳处一线亮边;中间那道坡上是成片的橡树林;山梁之间卧着暮霭
  function glRidges(G) {
    return function (P) {
      var g = P.g(), B = G.base, sx = G.sun[0], x, k, L;
      var COL = [['#bcadc6', .74, .3], ['#9c8fa9', .82, .4], ['#7e7386', .88, .52]];
      for (L = 0; L < 3; L++) {
        var pts = []; for (x = -20; x <= 1020; x += 3) pts.push([x, gRidge(G, x, L)]);
        var poly = pts.concat([[1020, B + 12], [-20, B + 12]]), c = COL[L], top = B - (L === 0 ? 76 : L === 1 ? 46 : 22);
        P.fill(poly, P.lg(0, top, 0, B + 12, [[0, c[0], c[1]], [.7, P.mix(c[0], '#e7d4cf', .3), c[1] * .8], [1, '#e9d8d2', c[2]]]), { smooth: false });
        g.save(); P.trace(g, poly, true, false); g.clip();
        if (L === 1) for (k = 0; k < 520; k++) { x = P.rnd(-10, 1010); var ty = gRidge(G, x, 1), yy = ty + P.rnd(1, (B - ty) * .8 + 2); P.dab(x, yy, P.rnd(1.2, 3.2) / G.asp, P.rnd(.8, 2), 0, P.pick(['#857a8e', '#7d7387', '#93889b']), P.rnd(.25, .55)); }
        if (L === 2) for (k = 0; k < 420; k++) { x = P.rnd(-10, 1010); var t2 = gRidge(G, x, 2), y2 = t2 + P.rnd(.5, (B - t2) + 3); P.dab(x, y2, P.rnd(1.4, 3.8) / G.asp, P.rnd(1, 2.4), 0, P.pick(['#6f6676', '#776d7d', '#837887']), P.rnd(.25, .5)); }
        for (k = 0; k < 140; k++) { x = P.rnd(-10, 1010); var tp = gRidge(G, x, L), d = (B - tp) * P.rnd(.25, .9), sl = P.rnd(-.5, .5); P.stroke([[x, tp + 1], [x + sl * d * .3, tp + d * .5], [x + sl * d * .5, tp + d]], P.rnd(.6, 2), P.R() < .6 ? P.mix(c[0], '#5f566a', .25) : '#dcccd0', { a: P.rnd(.08, .22) }); }
        g.fillStyle = P.lg(0, B - 16, 0, B + 12, [[0, '#efe0db', 0], [1, '#efe0db', .5]]); g.fillRect(-20, B - 16, 1040, 28);
        g.restore();
        for (x = sx - 260; x < sx + 260; x += 2) { var f = Math.max(0, 1 - Math.abs(x - sx) / 260) * (L === 0 ? 1 : L === 1 ? .55 : .3); P.stroke([[x, gRidge(G, x, L) + .6], [x + 2, gRidge(G, x + 2, L) + .6]], .8 + 1.5 * f, '#f2a873', { a: .9 * f * f, beh: f > .45 ? 6 : 0 }); }
        if (L < 2) for (k = 0; k < 60; k++) { var yh = B + P.rnd(-10, 6), xh = P.rnd(-60, 1000), Lh = P.rnd(80, 300); P.stroke([[xh, yh], [xh + Lh * .5, yh + P.rnd(-1, 1)], [xh + Lh, yh]], P.rnd(2, 5), '#f4e6e0', { a: P.rnd(.06, .14), beh: 5 }); }
      }
    };
  }
  // 起伏的丘陵:远的淡而带暮色,近的暖而实;朝太阳的一侧(左)亮一些,背光的一面暗;草纹顺着坡走;顶上一线逆光的草尖
  var GPAL = { near: ['#d2b391', '#bf9f7c', '#977a62'], far: ['#e6d2bf', '#dcc6b2', '#cbb3a3'], side: ['#f1c398', '#5d5262'], slope: ['#6e5f63', '#f0c79f'],
    st: ['#c4a47e', '#b59672', '#d0b38d', '#a88c6b', '#dcc3a1'], rim: '#f1b886', gr: ['#a8905f', '#bba070', '#937d52', '#c6ab7a', '#d2b989'], grRim: ['#e8b07c', '#d9a26f', '#c99467'] };
  function hill(P, G, h, depth, rim, pal) {
    pal = pal || GPAL;
    var g = P.g(), B = G.base, x, k, top = [], ymin = 1e9;
    for (x = -20; x <= 1020; x += 4) { var yy = layerY(G, h, x); top.push([x, yy]); ymin = Math.min(ymin, yy); }
    var poly = top.concat([[1020, 1045], [-20, 1045]]), hz = 1 - depth;
    var lit = P.mix(pal.near[0], pal.far[0], hz * .7), mid = P.mix(pal.near[1], pal.far[1], hz * .7), dk = P.mix(pal.near[2], pal.far[2], hz * .7);
    P.fill(poly, P.lg(0, ymin, 0, ymin + 90 + 260 * depth, [[0, lit, .97], [.25, P.mix(lit, mid, .5), .97], [.55, mid, .97], [1, dk, .97]]), { smooth: false });
    g.save(); P.trace(g, poly, true, false); g.clip();
    g.fillStyle = P.lg(G.sun[0] - 200, 0, G.sun[0] + 900, 0, [[0, pal.side[0], .22], [.4, pal.side[0], .05], [1, pal.side[1], .12]]); g.fillRect(-20, ymin - 10, 1040, 1060 - ymin);
    // 每一道小起伏的背光面暗一点:沿顶线往下一窄条按坡向压暗或提亮
    for (x = -20; x < 1020; x += 6) { var y1 = layerY(G, h, x), y2 = layerY(G, h, x + 6), sl = (y2 - y1) / 6; P.stroke([[x, y1 + 2], [x, y1 + 20 + 30 * depth]], 6.5, sl > 0 ? pal.slope[0] : pal.slope[1], { a: Math.min(.16, Math.abs(sl) * .5) }); }
    // 梯田:顺着顶线往下几道石埂,埂下一线影、埂上一线亮
    if (pal.terr) for (var j = 1; j <= pal.terr; j++) { var off = j * (10 + 26 * depth) * (1 + j * .12), line = top.map(function (q) { return [q[0], q[1] + off + 2 * Math.sin(q[0] * .03 + j)]; }); P.stroke(line, 1.2 + 2.2 * depth, '#878064', { a: .42 }); P.stroke(line.map(function (q) { return [q[0], q[1] - 1.6 - 1.5 * depth]; }), .8 + 1.2 * depth, '#f3eed8', { a: .42 }); }
    for (k = 0; k < 900 + 1500 * depth; k++) {
      x = P.rnd(-20, 1020); var ty = layerY(G, h, x), y = ty + Math.pow(P.R(), 1.3) * (1045 - ty), sc = .15 + .85 * depth * Math.min(1, (y - B) / (1000 - B) + .3), dy = (layerY(G, h, x + 6) - ty) * Math.max(0, 1 - (y - ty) / 140);
      P.stroke([[x, y], [x + P.rnd(6, 26) * sc, y + dy * P.rnd(.6, 1) + P.rnd(-.4, .4)]], P.rnd(.4, 1.1) * (.45 + sc), P.vary(P.pick(pal.st), .03), { a: P.rnd(.12, .32) * (.5 + .5 * depth) });
    }
    g.restore();
    if (rim) for (x = -20; x < 1020; x += 3) { var f = Math.max(0, 1 - Math.abs(x - G.sun[0]) / 520) * .45 * (h.bx != null ? 1 - Math.exp(-Math.pow((x - h.bx) * G.asp / h.bw * 2.4, 2)) : 1); if (f < .05) continue; P.stroke([[x, layerY(G, h, x) + .5], [x + 3, layerY(G, h, x + 3) + .5]], .7 + 1.2 * f, pal.rim, { a: .7 * f, beh: f > .5 ? 6 : 0 }); }
    for (k = 0; k < 40 + 90 * depth; k++) { x = P.rnd(-10, 1010); var cy = layerY(G, h, x); blades(P, x, cy + P.rnd(0, 3), .08 + .3 * depth, 4 + Math.round(6 * depth), rim ? pal.grRim : pal.gr, G.asp, 4); }
  }
  // 粗糙斑驳的山坡:底色远的淡紫带雾、近的土黄;大块深浅不一的色斑;向阳的坡亮、背阳的暗;顺着坡的梯田纹;
  // 一行行的树点(橄榄与橡树林),裸露的土块与岩石;近的再加草纹;每一道山梁脚下的谷里卧着雾
  function hillR(P, G, L, t, rim) {
    var g = P.g(), B = G.base, sx = G.sun[0], x, k, j, top = [], ymin = 1e9, ymax = -1e9, haze = '#ecdcd6';
    for (x = -20; x <= 1020; x += 3) { var yy = layerY(G, L, x); top.push([x, yy]); ymin = Math.min(ymin, yy); ymax = Math.max(ymax, yy); }
    var poly = top.concat([[1020, 1045], [-20, 1045]]);
    var base = t < .5 ? P.mix('#b9abbf', '#c2a68b', t * 2) : P.mix('#c2a68b', '#b4946f', (t - .5) * 2), dark = P.mix(base, t < .5 ? '#7a6f84' : '#7a6656', .42);
    // 上沿深、往下渐渐融进谷里的雾;近的几道雾少
    P.fill(poly, P.lg(0, ymin, 0, ymax + 30 + 150 * t, [[0, dark, .97], [.28, base, .97], [1, P.mix(base, haze, .72 * (1 - t)), .97]]), { smooth: false });
    if (t < .7) P.stroke(top, 1.2 + 1.5 * t, P.mix(dark, '#5f5566', .3), { a: .3 });
    g.save(); P.trace(g, poly, true, false); g.clip();
    // 大块深浅不一的色斑:裸土、草坡、阴影
    for (k = 0; k < 26 + 44 * t; k++) { x = P.rnd(-40, 1040); var ty = layerY(G, L, x), w = P.rnd(30, 140) * (.5 + t); P.dab(x, ty + P.rnd(4, 30 + 150 * t), w / G.asp, w * P.rnd(.14, .3), P.rnd(-.25, .25), P.pick(t < .45 ? ['#c9bccb', '#a99cae', '#d6c8cc'] : ['#d7b994', '#b0885f', '#c8a47c', '#a08e7c', '#dcc4a3', '#9c8a6e']), P.rnd(.14, .3) * (t > .7 ? 1.45 : 1)); }
    // 向阳与背阳:顺着坡的软色块
    for (x = -20; x < 1020; x += 6) { var y1 = layerY(G, L, x), y2 = layerY(G, L, x + 6), sl = (y2 - y1) / 6, lit = sl * (sx > x ? 1 : -1) > 0, m = Math.min(1, Math.abs(sl) * 2.2); if (m < .08) continue; for (var o2 = 0; o2 < 3; o2++) { var of2 = 4 + o2 * (6 + 14 * t); P.stroke([[x, y1 + of2], [x + 6, y2 + of2]], 5 + 10 * t, lit ? '#f1cba1' : '#6d6273', { a: (.09 * m + .03) * (1 - o2 * .3) }); } }
    // 梯田纹
    for (k = 0; k < 4 + 7 * t; k++) { var off = P.rnd(8, 30 + 120 * t), xa = P.rnd(-40, 900), xb = xa + P.rnd(60, 280), pts = []; for (x = xa; x <= xb; x += 6) pts.push([x, layerY(G, L, x) + off + 2 * Math.sin(x * .05 + k)]); P.stroke(pts, .7 + 1.4 * t, P.mix(base, '#6f5f58', .4), { a: .07 + .07 * t }); }
    // 一片片成行的林子;林子之间零星几棵
    var TR = t < .45 ? ['#968aa0', '#8c8197', '#a094a8'] : ['#6c6f55', '#77775b', '#63664d', '#7f7d5c'];
    for (k = 0; k < (t < .45 ? 0 : 3 + 6 * t); k++) {
      var gx = P.rnd(-40, 1040), gy = layerY(G, L, gx) + P.rnd(4, 20 + 130 * t), gw = P.rnd(25, 110) * (.6 + t), gh = P.rnd(6, 22) * (.5 + 1.2 * t), sp = (2.2 + 4.5 * t), rowsN = Math.max(2, Math.round(gh / sp)), sz = (.7 + 2.3 * t);
      for (j = 0; j < rowsN; j++) {
        var ry = gy - gh / 2 + j * sp, half = gw * Math.sqrt(Math.max(0, 1 - Math.pow((j - rowsN / 2) / (rowsN / 2 + .5), 2))), sxp = sp * 1.3 / G.asp;
        for (var xx = gx - half / G.asp; xx < gx + half / G.asp; xx += sxp * P.rnd(.85, 1.2)) {
          if (P.R() < .12) continue;
          var yy2 = ry + (layerY(G, L, xx) - layerY(G, L, gx)) * .6 + P.rnd(-.6, .6);
          P.dab(xx, yy2, sz * P.rnd(.8, 1.2) / G.asp, sz * .75, 0, P.mix(P.pick(TR), haze, (1 - t) * .2), .3 + .2 * t);
          if (t > .5 && P.R() < .45) P.dab(xx + (sx > xx ? 1 : -1) * sz * .4 / G.asp, yy2 - sz * .3, sz * .45 / G.asp, sz * .3, 0, '#e8b787', .35);
        }
      }
    }
    for (k = 0; k < (t < .45 ? 0 : 14 + 40 * t); k++) { x = P.rnd(-20, 1020); var sz2 = (.8 + 2.4 * t) * P.rnd(.7, 1.2); P.dab(x, layerY(G, L, x) + P.rnd(3, 25 + 140 * t), sz2 / G.asp, sz2 * .75, 0, P.pick(TR), .5); }
    // 裸土与岩石
    for (k = 0; k < (t < .45 ? 6 : 12 + 30 * t); k++) { x = P.rnd(-20, 1020); var ty3 = layerY(G, L, x), sz3 = (1 + 3.4 * t) * P.rnd(.6, 1.4); P.dab(x, ty3 + P.rnd(2, 20 + 130 * t), sz3 * 1.6 / G.asp, sz3 * .7, P.rnd(-.4, .4), P.pick(['#e4d8c6', '#d9ccb7', '#c39a72', '#b98a62']), .45 + .3 * t); }
    if (t > .6) for (k = 0; k < 1300 * t; k++) { x = P.rnd(-20, 1020); var ty4 = layerY(G, L, x), y4 = ty4 + Math.pow(P.R(), 1.3) * (1045 - ty4); P.stroke([[x, y4], [x + P.rnd(4, 16), y4 + P.rnd(-.5, .5)]], P.rnd(.4, 1), P.vary(P.pick(GPAL.st), .03), { a: P.rnd(.08, .22) }); }
    g.restore();
    for (x = -20; x < 1020; x += 3) { var f = Math.max(0, 1 - Math.abs(x - sx) / 480) * (rim ? .5 : .32) * (L.bx != null ? 1 - Math.exp(-Math.pow((x - L.bx) * G.asp / L.bw * 2.4, 2)) : 1); if (f < .05) continue; P.stroke([[x, layerY(G, L, x) + .5], [x + 3, layerY(G, L, x + 3) + .5]], .6 + 1.1 * f, '#f1b886', { a: .7 * f }); }
    for (k = 0; k < 30 + 70 * t; k++) { x = P.rnd(-10, 1010); var cy = layerY(G, L, x); if (t > .5) blades(P, x, cy + P.rnd(0, 3), .06 + .26 * t, 3 + Math.round(5 * t), GPAL.gr, G.asp, 4); }
  }
  // 远处的谷地与几道远的起伏;太阳那边的一片被余晖照亮
  function glGround(G) {
    return function (P) {
      var g = P.g(), B = G.base, sx = G.sun[0], k, x, y;
      g.fillStyle = P.lg(0, B, 0, 1010, [[0, '#e3c9ae', .5], [.12, '#d8bc98', .62], [.5, '#c8a983', .75], [1, '#a88b6b', .86]]);
      g.fillRect(-20, B, 1040, 1030 - B);
      g.save(); g.translate(sx, B + 4); g.scale(1 / G.asp, .2);
      g.fillStyle = P.rg(0, 0, 0, 1200, [[0, '#f2bb8c', .55], [.25, '#f1c9a6', .22], [1, '#efd6c2', 0]]); g.beginPath(); g.arc(0, 0, 1200, 0, 6.2832); g.fill(); g.restore();
      for (k = 0; k < 900; k++) { y = B + 3 + Math.pow(P.R(), 1.4) * 80; x = P.rnd(-20, 1020); P.stroke([[x, y], [x + P.rnd(6, 20), y + P.rnd(-.4, .4)]], P.rnd(.4, .9), P.pick(['#d0b38d', '#c4a47e', '#dcc3a1']), { a: P.rnd(.12, .28) }); }
      G.layers.forEach(function (L) { hillR(P, G, L, L.t, false); });
    };
  }
  // 石堆所在的圆丘:顶上一线逆光;一条踩出来的小路从左下弯上丘顶
  function glKnoll(G) {
    return function (P) {
      var hp = G.heap, k;
      hillR(P, G, G.kn, .78, true);
      var a0 = [G.tall ? 300 : 360, 1035], a1 = [hp.x - hp.w * .9 / G.asp, hp.y + 6];
      for (k = 0; k < 900; k++) {
        var u = Math.pow(P.R(), .8), px = a0[0] + (a1[0] - a0[0]) * (1 - Math.pow(1 - u, 1.5)) + 42 * Math.sin(u * 3.3) * (1 - u), py = a0[1] + (a1[1] - a0[1]) * u, wd = (1 - u) * 22 + 2;
        P.stroke([[px + P.rnd(-1, 1) * wd / G.asp, py], [px + P.rnd(-1, 1) * wd / G.asp + P.rnd(3, 12) * (1 - u * .7), py + P.rnd(-.4, .4)]], P.rnd(.5, 1.2) * (1.2 - u), P.pick(['#d6bd98', '#ccb18b', '#ddc6a2']), { a: P.rnd(.12, .24) });
      }
    };
  }
  // 近处的几道起伏:压得低、暗一些,托住画面
  function glFore(G) { return function (P) { hillR(P, G, G.fore, 1, false); }; }
  // 影子:背着光,从柱子与石堆脚下顺着坡朝背着太阳的一侧拉得很长;只是几缕极淡、边缘参差的暗,越远越淡,直到化进山坡里
  function glShadows(G) {
    return function (P) {
      var hp = G.heap, pl = G.pillar, sg = G.sun[0] > hp.x ? -1 : 1, r = lcg(67);
      [[pl.x - pl.w * .5, pl.x + pl.w * .5, pl.y, pl.h * 3.4, 12], [hp.x - hp.w * .9 / G.asp, hp.x + hp.w * .9 / G.asp, hp.y, hp.h * 4.2, 24]].forEach(function (q) {
        var xl = q[0], xr = q[1], y0 = q[2], L = q[3], k, j;
        for (k = 0; k < q[4]; k++) {
          var bx = xl + (xr - xl) * r(), len = L * (.45 + .55 * r()), ang = (r() - .5) * .3, dx = sg * len * (.85 + ang) / G.asp, dy = len * (.42 + ang * .3), a0 = .03 + .03 * r(), wd = 2 + 5 * r(), pts = [];
          for (j = 0; j <= 14; j++) { var u = j / 14; pts.push([bx + dx * u + (r() - .5) * 4 * u / G.asp, y0 + dy * u + (r() - .5) * 2 * u]); }
          for (j = 0; j < 14; j++) P.stroke([pts[j], pts[j + 1]], wd * (1 + j / 10), '#6f6878', { a: a0 * Math.pow(1 - j / 14, 1.6) });
        }
        P.fill(P.ellP((xl + xr) / 2 + sg * (xr - xl) * .2, y0 + 2, (xr - xl) * .55, 2.6, 0, 16), '#6f6878', { a: .05 });
      });
    };
  }
  // 两处营地:低矮的黑羊毛帐篷,几根撑杆顶起几个尖;朝太阳的边上一线暖光;中间升起一缕炊烟,往一边飘散;旁边零星的羊
  function glCamps(G) {
    return function (P) {
      var sx = G.sun[0];
      G.camps.forEach(function (cp, ci) {
        var cx = cp[0], cy = cp[1], n = cp[2], k, r = lcg(31 + ci * 7);
        for (k = 0; k < n; k++) {
          var x = cx + (r() - .5) * 40 / G.asp + k * 12 / G.asp - n * 6 / G.asp, y = cy + (r() - .5) * 6, w = (9 + 6 * r()) / G.asp, h = 5 + 3 * r();
          var pts = [[x - w, y], [x - w * .92, y - h * .7], [x - w * .5, y - h * .88], [x - w * .22, y - h * .68], [x, y - h], [x + w * .22, y - h * .7], [x + w * .5, y - h * .9], [x + w * .92, y - h * .66], [x + w, y]];
          P.fill(P.ellP(x + w * .5, y + .6, w * 1.3, 1.3, 0, 16), '#6c5c5e', { a: .25 });
          P.fill(pts, P.lg(0, y - h, 0, y, [[0, '#55484a', 1], [1, '#463b3e', 1]]), { a: .92 });
          var lit = x > sx ? pts.slice(0, 5) : pts.slice(4);
          P.stroke(lit, .7, '#eea477', { a: .55 });
          P.stroke([[x - w * .15, y], [x - w * .15, y - h * .5]], .8, '#2f2729', { a: .5 });
        }
        var smx = cx + (r() - .5) * 10 / G.asp, sy0 = cy - 6, path = [];
        for (k = 0; k <= 14; k++) { var u = k / 14; path.push([smx + Math.pow(u, 1.7) * 38 / G.asp + Math.sin(u * 5 + ci) * 2.2 / G.asp, sy0 - u * 64]); }
        for (k = 0; k < path.length - 1; k++) P.stroke([path[k], path[k + 1]], 2 + k * .6, '#bdb3bb', { a: .62 * Math.pow(1 - k / 14, 1.2), beh: 5 });
        for (k = 0; k < 14; k++) { var ax = cx + (r() - .2) * 80 / G.asp, ay = cy + 4 + r() * 12; P.dab(ax, ay, 1.1 / G.asp, .7, 0, P.pick(['#5d5050', '#6d605c', '#e9ddd0']), .7); }
      });
    };
  }
  // 橡树:一截粗短的干分出几枝,树冠宽而低,是几团叶簇连成的一片,底下平一些;背着光大半在暗处,朝太阳的边上镶一圈暖光;远的只是一小团
  function oak(P, G, x, y, s) {
    var k, c, sunL = G.sun[0] < x, cy = y - s * .56, rx = s * .36 / G.asp, ry = s * .3;
    P.fill(P.ellP(x + (sunL ? 1 : -1) * s * .5 / G.asp, y + s * .02, s * .5 / G.asp, s * .05, 0, 18), '#6a5b5a', { a: .22 });
    P.stroke([[x, y], [x - s * .02 / G.asp, y - s * .16], [x + s * .01 / G.asp, y - s * .32]], s * .07 + .5, '#4d4340', { a: .92 });
    [[-.2, -.46], [.18, -.48], [-.04, -.56]].forEach(function (b) { P.stroke([[x, y - s * .28], [x + b[0] * s * .5 / G.asp, y + b[1] * s * .9], [x + b[0] * s / G.asp, y + b[1] * s]], s * .03 + .4, '#4d4340', { a: .85 }); });
    var CL = [[-.62, .2], [-.2, .28], [.24, .26], [.6, .18], [-.4, -.22], [.06, -.3], [.42, -.18], [-.08, -.62], [.28, -.56]];
    for (c = 0; c < CL.length; c++) {
      var ccx = x + CL[c][0] * rx + P.rnd(-.05, .05) * s / G.asp, ccy = cy + CL[c][1] * ry + P.rnd(-.03, .03) * s;
      for (k = 0; k < 8; k++) P.dab(ccx + P.rnd(-.09, .09) * s / G.asp, ccy + P.rnd(-.07, .06) * s, s * P.rnd(.06, .1) / G.asp, s * P.rnd(.05, .08), 0, P.pick(['#5d5d4c', '#66644f', '#585746', '#6e6a52', '#727058']), .94);
    }
    for (k = 0; k < 10; k++) P.dab(x + P.rnd(-.7, .7) * rx, cy + ry * P.rnd(.3, .5), s * P.rnd(.06, .1) / G.asp, s * .035, 0, '#4b4c40', .45);
    for (k = 0; k < 18; k++) {
      var a2 = (sunL ? Math.PI : 0) + P.rnd(-1.4, 1.2) * (sunL ? -1 : 1), bx = x + Math.cos(a2) * rx * 1.02, by = cy + Math.sin(a2) * ry * .95 - s * .03;
      P.dab(bx, by, s * P.rnd(.03, .055) / G.asp, s * P.rnd(.02, .04), 0, '#e9ae7a', P.rnd(.35, .6));
    }
  }
  function glOaks(G, near) {
    return function (P) { G.oaks.forEach(function (o) { if ((o[2] > 60) === near) oak(P, G, o[0], o[1], o[2]); }); };
  }
  // 石堆:一个低而宽的圆丘,野石有大有小、棱角分明,靠下的大、靠上的小;背着光,朝太阳的一侧与顶上一线暖光;零星地衣;
  // 柱子立在石堆后沿,先画柱子,石头压住它的脚
  // 石堆:大小不一、带棱角的碎石乱堆成一个小冢,几块大的压在底下和前面,小的塞在缝里;每块分出几个面,朝太阳的面亮、背光的面暗,
  // 块与块之间一道石缝;石色是土黄、灰与锈红,偶有地衣;脚下撒一圈碎石与砂土。柱子立在石堆后面,先画柱子,石块压住它的脚
  function rubble(P, G, st, sunL) {
    var n = st.n, pts = [], j, rr = lcg(91 + st.seed), rx = st.rx, ry = st.ry, a0 = rr() * 6.2832;
    for (j = 0; j < n; j++) { var a = a0 + (j + rr() * .7) / n * 6.2832, rad = .72 + .4 * rr(); pts.push([st.x + Math.cos(a) * rx * rad, st.y + Math.sin(a) * ry * rad]); }
    var base = st.col, lit = P.mix(base, '#f8d6a8', .5), shade = P.mix(base, '#8c7d74', .38), deep = P.mix(base, '#73676a', .45);
    var L = sunL ? [-.72, -.69] : [.72, -.69], rp = [st.x + (sunL ? -1 : 1) * rx * .18, st.y - ry * .28];
    for (j = 0; j < n; j++) {
      var p0 = pts[j], p1 = pts[(j + 1) % n], ex = (p1[0] - p0[0]) * G.asp, ey = p1[1] - p0[1], el = Math.hypot(ex, ey) || 1, nx = ey / el, ny = -ex / el;
      var cx = (p0[0] + p1[0]) / 2 - st.x, cy = (p0[1] + p1[1]) / 2 - st.y; if (nx * cx * G.asp + ny * cy < 0) { nx = -nx; ny = -ny; }
      var b = nx * L[0] + ny * L[1], k = Math.max(0, Math.min(1, (b + 1) / 2 + (rr() - .5) * .15));
      P.fill([rp, p0, p1], k > .55 ? P.mix(base, lit, (k - .55) / .45) : P.mix(deep, shade, k / .55 * .9 + .1), { a: .98, smooth: false });
    }
    P.fill([rp, pts[0], pts[Math.floor(n / 2)]], P.mix(base, lit, .2), { a: .25, smooth: false });
    for (j = 0; j < n; j++) { var q0 = pts[j], q1 = pts[(j + 1) % n], low = (q0[1] + q1[1]) / 2 > st.y; P.stroke([q0, q1], .5 + ry * .05, low ? '#77696a' : '#f5c896', { a: low ? .32 : .5, beh: !low && st.top ? 6 : 0 }); }
    if (rr() < .4) P.dab(st.x + (rr() - .5) * rx * .8, st.y - ry * (.1 + .3 * rr()), rx * .3, ry * .22, rr() * 3, P.pick(['#b8b88f', '#a9ad86', '#c2bf98']), .5);
  }
  function glHeap(G) {
    return function (P) {
      var g = P.g(), hp = G.heap, hw = hp.w / G.asp, k, r = lcg(53), list = [], sunL = G.sun[0] < hp.x, sd = sunL ? -1 : 1;
      var COLS = ['#d8bf90', '#d0b893', '#c1b8a9', '#d5c2a2', '#bdb3a5', '#ccb592', '#c8ad86'];
      // 背后一圈淡淡的余晖,偏向太阳那边
      g.save(); g.translate(hp.x + sd * hw * .35, hp.y - hp.h * 1.1); g.scale(1 / G.asp, .8);
      g.fillStyle = P.rg(0, 0, 0, hp.w * 1.9, [[0, '#f7cf9f', .34], [.45, '#f6d5b0', .14], [1, '#f4dcc6', 0]]); g.beginPath(); g.arc(0, 0, hp.w * 1.9, 0, 6.2832); g.fill(); g.restore();
      drawStone(P, G, G.pillar);
      function col() { var c = r() < .1 ? '#c48d66' : COLS[(r() * COLS.length) | 0]; return P.mix(c, '#dcc4a6', .15); }
      // 堆的底色:碎石缝里的暗,朝太阳的一侧亮一些
      var body = [], ub0;
      for (ub0 = -.92; ub0 <= .921; ub0 += .08) body.push([hp.x + ub0 * hw, hp.y - hp.h * .72 * Math.pow(Math.max(0, 1 - ub0 * ub0 / .85), .8)]);
      body.push([hp.x + hw * .95, hp.y + 1], [hp.x - hw * .95, hp.y + 1]);
      P.fill(body, P.lg(hp.x + (sunL ? -1 : 1) * hw, hp.y - hp.h, hp.x - (sunL ? -1 : 1) * hw, hp.y, [[0, '#c9b598', .95], [.6, '#ae9e90', .95], [1, '#9b8d85', .95]]), { smooth: false });
      var halo = body.slice(0, -2).filter(function (q) { return (q[0] - hp.x) * sd > -hw * .2; });
      // 堆:按小冢的轮廓随手撒,越往上越小越稀;几块大的落在底下与前面
      for (k = 0; k < 30; k++) {
        var u = (r() + r() - 1) * 1.08, hd = Math.pow(Math.max(0, 1 - u * u), .7), v = hd * Math.pow(r(), .55);
        var sz = hp.h * (.2 + .16 * r()) * (1 - .3 * v), x = hp.x + u * hw * (1 - .1 * v), y = hp.y - v * hp.h * .95 + sz * .3;
        list.push({ x: x, y: y, rx: sz * (1 + .5 * r()) / G.asp, ry: sz * (.62 + .3 * r()), n: 5 + ((r() * 3) | 0), col: col(), top: v > .55, seed: k });
      }
      for (k = 0; k < 5; k++) { var ub = (k - 2) / 2.3 + (r() - .5) * .2, szb = hp.h * (.26 + .1 * r()); list.push({ x: hp.x + ub * hw * .8, y: hp.y - szb * .3 + r() * 3, rx: szb * (1.15 + .4 * r()) / G.asp, ry: szb * (.6 + .2 * r()), n: 6, col: col(), top: false, seed: 60 + k }); }
      for (k = 0; k < 9; k++) { var us = (r() * 2 - 1) * 1.6, szs = hp.h * (.04 + .06 * r()); list.push({ x: hp.x + us * hw, y: hp.y + 2 + r() * 9, rx: szs * (1 + .5 * r()) / G.asp, ry: szs * .65, n: 5, col: col(), top: false, seed: 80 + k }); }
      list.sort(function (a, b) { return a.y - b.y; });
      list.forEach(function (st) { rubble(P, G, st, sunL); });
      // 朝太阳的一侧,石堆的轮廓镶一线逆光
      list.forEach(function (st) { if ((st.x - hp.x) * sd > 0 && st.y < hp.y - hp.h * .2) P.stroke([[st.x - st.rx * .2 * sd, st.y - st.ry * .95], [st.x + st.rx * .9 * sd, st.y - st.ry * .4]], 1 + st.ry * .08, '#f8cc95', { a: .55, beh: 6 }); });
      if (halo.length > 1) P.stroke(halo.map(function (q) { return [q[0] + sd * .6, q[1] - 1.2]; }), 2.2, '#f7c891', { a: .28, beh: 6 });
      // 底边不齐:最下面几块石头高低错落,有的落在坡上
      for (k = 0; k < 10; k++) { var ue = (r() * 2 - 1) * 1.05, xe = hp.x + ue * hw, se = hp.h * (.12 + .1 * r()); rubble(P, G, { x: xe, y: layerY(G, G.kn, xe) + 2 + r() * 7, rx: se * (1.1 + .5 * r()) / G.asp, ry: se * .62, n: 5 + ((r() * 2) | 0), col: col(), top: false, seed: 120 + k }, sunL); }
      // 石堆脚下一圈挨得较密的中等碎石,把石堆和坡面接上
      for (k = 0; k < 46; k++) {
        var ub = (r() + r() - 1) * 1.25, xb = hp.x + ub * hw, sb = hp.h * (.09 + .09 * r()) * (1 - .3 * Math.abs(ub));
        rubble(P, G, { x: xb, y: layerY(G, G.kn, xb) - 2 + r() * (8 + 14 * (1 - Math.abs(ub) / 1.3)), rx: sb * (1.1 + .5 * r()) / G.asp, ry: sb * .62, n: 5 + ((r() * 2) | 0), col: P.mix(col(), '#cdb393', .15), top: false, seed: 200 + k }, sunL);
      }
      // 左侧:坡往下落得快,从石堆左脚到坡面堆一道连续的碎石坡;先垫一层碎石缝里的暗,再密密地叠石块,越往左越矮越小,落到坡面上
      var xL0 = hp.x - hw * .7, xL1 = hp.x - hw * 1.22, talus = [];
      function tTop(x) { var u = Math.max(0, Math.min(1, (xL0 - x) / (xL0 - xL1))), gr0 = layerY(G, G.kn, x); return gr0 - Math.max(0, gr0 - hp.y + 2) * Math.pow(1 - u, 1.15) - 2 * (1 - u); }
      for (var xt = xL0 + 4; xt >= xL1; xt -= 2) talus.push([xt, tTop(xt)]);
      for (xt = xL1; xt <= xL0 + 4; xt += 2) talus.push([xt, layerY(G, G.kn, xt) + 4]);
      P.fill(talus, P.lg(xL1, 0, xL0, 0, [[0, '#bba78f', .6], [.5, '#ad9d90', .9], [1, '#a29489', .95]]), { smooth: false });
      for (k = 0; k < 38; k++) {
        var ut = Math.pow(r(), .9), xt2 = xL0 + 4 - ut * (xL0 + 4 - xL1), yT = tTop(xt2), yG = layerY(G, G.kn, xt2) + 2, st2 = hp.h * (.13 - .07 * ut) * (.65 + .6 * r());
        rubble(P, G, { x: xt2, y: yT + (yG - yT) * Math.pow(r(), .7) + st2 * .2, rx: st2 * (1.1 + .5 * r()) / G.asp, ry: st2 * .62, n: 5 + ((r() * 2) | 0), col: P.mix(col(), '#cdb393', .12 + .25 * ut), top: false, seed: 300 + k }, sunL);
      }
      // 往下散开的碎石:三五块一簇贴在坡面上,扁而宽,底下一道暗、背着太阳拖一小块影,周围几根草;离石堆越远簇越小越稀,颜色越接近坡上的土
      function pebble(x, y, sz, al, tt) {
        var q = [], m, a0 = r() * 6, cc = P.mix(col(), '#cdb393', .2 + .5 * tt);
        P.fill(P.ellP(x - sd * sz * .5 / G.asp, y + sz * .35, sz * 1.5 / G.asp, sz * .32, 0, 12), '#7d7070', { a: .26 * al });
        for (m = 0; m < 5; m++) { var aa = a0 + (m + r() * .6) / 5 * 6.2832, rd = .78 + .35 * r(); q.push([x + Math.cos(aa) * sz * 1.3 * rd / G.asp, y + Math.sin(aa) * sz * .55 * rd - (Math.sin(aa) < 0 ? sz * .15 : 0)]); }
        P.fill(q, P.lg(x, y - sz * .6, x, y + sz * .5, [[0, P.mix(cc, '#f0caa0', .2), 1], [.55, cc, 1], [1, P.mix(cc, '#857770', .4), 1]]), { a: .5 + .45 * al, smooth: false });
        P.stroke([[x - sz * 1.2 / G.asp, y + sz * .3], [x + sz * 1.2 / G.asp, y + sz * .32]], .5 + sz * .1, '#5f5455', { a: .35 * al });
      }
      for (k = 0; k < 34; k++) {
        var tt = Math.pow(r(), 1.2), ux = (r() * 2 - 1) * (1.05 + 1.15 * tt), cx2 = hp.x + ux * hw, cy2 = layerY(G, G.kn, cx2) + 4 + tt * 62 + Math.max(0, -ux - 1) * 8, al = Math.pow(1 - tt, 1.3), n3 = 1 + Math.round((1 - tt) * 4 * r());
        for (var j3 = 0; j3 < n3; j3++) {
          var px3 = cx2 + (r() - .5) * hp.h * .35 / G.asp, py3 = cy2 + (r() - .5) * 2.5, sz3 = hp.h * (.085 - .05 * tt) * (.6 + .7 * r());
          if (sz3 < .6) continue;
          pebble(px3, py3, sz3, al, tt);
        }
        if (r() < .7) blades(P, cx2 + (r() - .5) * hp.h * .3 / G.asp, cy2 + 1, .08 + .1 * (1 - tt), 4, GPAL.gr, G.asp, 4);
      }
      for (k = 0; k < 120; k++) { var t2 = Math.pow(r(), 1.5), gx2 = hp.x + (r() * 2 - 1) * (1 + 1.1 * t2) * hw; P.dab(gx2, layerY(G, G.kn, gx2) + 3 + t2 * 60 + r() * 2, (.4 + .7 * r()) / G.asp, .3 + .35 * r(), 0, P.pick(['#a8937a', '#9a8670', '#b8a184']), .45 * Math.pow(1 - t2, 1.6)); }
    };
  }
  // 暮霭:谷地里与圆丘脚下一层薄薄的,慢慢漂
  function glMist(G) {
    return function (P) {
      var B = G.base, kn = G.kn, k, x, y, L;
      for (k = 0; k < 30; k++) { y = B + 20 + P.rnd(0, 70); x = P.rnd(-40, 1000); L = P.rnd(90, 280); P.stroke([[x, y], [x + L * .5, y + P.rnd(-.8, .8)], [x + L, y]], P.rnd(2, 5), '#f5ebe5', { a: P.rnd(.03, .08), beh: 5 }); }
    };
  }
  function glNear(G) {
    return function (P) {
      var B = G.base, k;
      for (k = 0; k < 46; k++) { var r = .72 + .28 * P.R(), y = B + r * (1000 - B) + 24; blades(P, P.rnd(-10, 1010), y, .55 + .5 * P.R(), 9 + Math.round(12 * P.R()), ['#a08a5e', '#b9a070', '#8f7b52', '#c8ad7e', '#7f6c4e', '#d6bd8f'], G.asp, 4); }
    };
  }
  function gileadScene() {
    return function (S, P, V) {
      var G = gilead(V), B = G.base, hp = G.heap, scr = [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 32], pt = G.pillar.y - G.pillar.h * 1.06;
      S.add({ paint: glSky(G), box: [-20, B - 480, 1020, B + 12], moving: true, weight: .4, blur: 1.4, z: 0, raw: scr });
      S.add({ paint: glSun(G), box: [G.sun[0] - G.sun[2] * 2.5 / G.asp, G.sun[1] - G.sun[2] * 2.5, G.sun[0] + G.sun[2] * 2.5 / G.asp, G.sun[1] + G.sun[2] * 2.5], moving: true, weight: 5, blur: .5, z: .5, raw: scr });
      S.add({ paint: glRidges(G), box: [-20, B - 100, 1020, B + 14], moving: true, weight: .9, blur: .8, z: 1, raw: scr });
      S.add({ paint: glGround(G), box: [-20, B - 80, 1020, 1045], moving: true, weight: .8, blur: .7, z: 2, raw: scr });
      S.add({ paint: glCamps(G), box: [-20, B - 80, 1020, B + 70], moving: true, weight: 1.6, blur: .5, z: 3, raw: scr });
      S.add({ paint: glOaks(G, false), box: [-20, B - 30, 1020, B + 90], moving: true, weight: 1.4, blur: .5, z: 3.5, raw: scr });
      S.add({ paint: glKnoll(G), box: [-20, G.kn.top - 12, 1020, 1045], moving: true, weight: .85, blur: .7, z: 4, raw: scr });
      S.add({ paint: glShadows(G), box: [-20, hp.y - G.pillar.h, 1020, 1040], moving: true, weight: .7, blur: 2, z: 4.5, raw: scr });
      S.add({ paint: glHeap(G), box: [hp.x - hp.w * 2.7 / G.asp, pt - 8, hp.x + hp.w * 2.7 / G.asp, hp.y + 104], moving: true, weight: 2.2, blur: .4, z: 5, raw: scr });
      S.add({ paint: glFore(G), box: [-20, G.fore.y0 - G.fore.amp * 1.4 - 10, 1020, 1045], moving: true, weight: .8, blur: .8, z: 5.5, raw: scr });
      S.add({ paint: glOaks(G, true), box: [-20, B + 40, 500, 1030], moving: true, weight: 1.2, blur: .5, z: 6, raw: scr });
      S.add({ paint: glMist(G), box: [-40, B + 10, 1020, G.kn.y0 + 20], moving: true, weight: .3, blur: 2, z: 6.5, raw: scr });
      S.add({ paint: glNear(G), box: [-20, B + (1000 - B) * .6, 1020, 1030], moving: true, weight: .9, blur: .5, z: 7, raw: scr });
      return function () {};
    };
  }
  function gileadAt(o) { var g = { lay: 'F', full: true, atmo: true, ambient: true, nobed: true, shed: false, sheen: .34, sheenD: [1.3, -.25], res: 1.6, fine: 1.45, areaFrac: .66, glow: [1, .88, .72], ground: ['#fbfaf6', '#141311'], dur: 2.8, sweep: { type: 'r', c: [.66, .6], spread: .7 }, still: 6, build: gileadScene() }; for (var k in o) g[k] = o[k]; return g; }
  GAL.push(gileadAt({ id: 'gend', cap: 'gend', sync: true }));
  GAL.push(gileadAt({ id: 'etym', cap: 'etym' }));

  /* ───────── Eravon 页:首屏加三页,每页一件东西;末页与词源是亭拿路上伊拿印的城门口 ───────── */
  var ERA = [];
  // 首屏 托管交易基础设施:牧杖、带子与圆筒印;沙顺着杖身从左下往右上聚起
  ERA.push(pic({ id: 'ehero', cap: 'ehero', img: 'ill/e0.jpg', sheen: .4, glow: [1, .92, .74], dur: 2.8, sweep: { type: 'x', spread: .8 }, build: picture() }));
  // 1 商品与交易:泥封球与陶筹;沙从破口向外聚起
  ERA.push(pic({ id: 'e1', cap: 'e1', img: 'ill/e1.jpg', sweep: { type: 'r', c: [.79, .49], spread: .65 }, build: picture() }));
  // 2 一单一合约:扎紧的皮钱袋与铅封;沙从袋底往上装满,铅封上的光隔一阵闪过
  ERA.push(pic({ id: 'e2', cap: 'e2', img: 'ill/e2.jpg', sheen: .4, sweep: { type: '-y', spread: .7 }, build: picture() }));
  // 3 争议与判决:由小到大的青铜量器;沙从小到大一只只聚起
  ERA.push(pic({ id: 'e3', cap: 'e3', img: 'ill/e3.jpg', sheen: .45, sweep: { type: 'x', spread: .7 }, build: picture() }));

  /* ───────── Eravon 页末:亭拿路上伊拿印的城门口 ───────── */
  // 创世记 38:12–14:剪羊毛的时节,犹大上亭拿去,她坐在亭拿路上的伊拿印城门口。春天的午后,光从左边来:天边一带淡蓝的犹大山地,
  // 前面是低缓的丘陵,坡上一道道梯田与橄榄林;右边一座土丘上是小城,城墙中间两座矮塔夹着城门;城门边有泉,一条土路从脚下弯上去,
  // 路上一小群山羊;近处梯田的石埂、春草和零星的红银莲花。坐标同吉甲
  function enaim(V) {
    var t = V.tall, base = V.hz * 1000 + (t ? 40 : 0), E = { base: base, asp: V.asp, tall: t }, B = base;
    E.sun = [-320, B - 200];
    var T = E.town = t ? { x: 690, y: B - 4, w: 215 } : { x: 760, y: B - 8, w: 196 };
    E.l1 = { y0: B + 30, amp: 24, f: .0044, sd: 5.3 };
    E.l2 = { y0: B + 96, amp: 48, f: .0032, sd: 9.1 };
    E.tell = { y0: B + 240, amp: 52, f: .0028, sd: 15.2, bx: T.x + T.w * .1 / V.asp, top: T.y + 3, bw: t ? 860 : 800, flat: true };
    E.fore = { y0: 1048, amp: 150, f: .0025, sd: 23.4 };
    E.gate = [T.x - T.w * .42 / E.asp, T.y];
    E.road = t ? [[250, 1040], [520, B + 300], [380, B + 110], [E.gate[0], E.gate[1] + 1]] : [[330, 1040], [560, B + 280], [420, B + 110], [E.gate[0], E.gate[1] + 1]];
    E.spring = [E.gate[0] - 30 / E.asp, layerY(E, E.tell, E.gate[0] - 30 / E.asp) + 8];
    return E;
  }
  var EPAL = { near: ['#c9c296', '#b2aa80', '#8f896a'], far: ['#e3e2d3', '#d9d8c8', '#cbcab9'], side: ['#f4e7c4', '#56605c'], slope: ['#5f6658', '#f3ead0'],
    st: ['#b9b385', '#aaa676', '#c7bf92', '#a19c70', '#d3cba2'], rim: '#f4ead0', gr: ['#9da36f', '#aeae7a', '#8c9462', '#b9b585', '#c4bd8f'], grRim: ['#c9c296', '#b9b585'] };
  // 远山与丘陵:天边一道淡蓝的山;前面两层低缓的丘陵,远的灰绿,近的嫩绿带金
  function eHill(E, x, k) {
    var B = E.base;
    if (k === 0) return B - (30 + 9 * P.fbm(x * .0036 + 5.2) + 3 * P.fbm(x * .015 + 1.3));
    if (k === 1) return B - (14 + 12 * P.fbm(x * .0052 + 17.4) + 2 * P.fbm(x * .022 + 4));
    return B - (2 + 7 * P.fbm(x * .0068 + 29.1) + 1.5 * P.fbm(x * .028 + 6));
  }
  function eSky(E) {
    return function (P) {
      var g = P.g(), B = E.base, k;
      g.fillStyle = P.lg(0, B - 260, 0, B + 8, [[0, '#eef0ee', 0], [.45, '#e9ece9', .2], [.8, '#e2e7e6', .42], [1, '#dde3e2', .58]]);
      g.fillRect(-20, B - 260, 1040, 268);
      // 斑驳:一大片若有若无的淡灰与暖白,横向拉开,越近天边越密
      for (k = 0; k < 220; k++) {
        var f = Math.pow(P.R(), 1.3), y = B - 14 - 230 * f, x = P.rnd(-60, 1060), w = P.rnd(40, 170) * (1.2 - f * .5), h = P.rnd(6, 22) * (1.1 - f * .5);
        P.dab(x, y, w / E.asp, h, P.rnd(-.06, .06), P.pick(['#d9dee0', '#e4dfd3', '#d2d7db', '#e8e2d6', '#dcdcd5']), P.rnd(.1, .26) * (1 - f * .55));
      }
      for (k = 0; k < 40; k++) { var y2 = B - 20 - 160 * Math.pow(P.R(), 1.2), x2 = P.rnd(-40, 980), L = P.rnd(80, 300); P.stroke([[x2, y2], [x2 + L * .5, y2 + P.rnd(-1.5, 1.5)], [x2 + L, y2 + P.rnd(-1, 1)]], P.rnd(3, 9), P.pick(['#d6dbde', '#e6e2d8']), { a: P.rnd(.06, .14), beh: 5 }); }
      // 高空的卷云:几道很大的丝缕,顺着一个方向拉长,一头带弯钩,极淡
      var BANDS = [[90, 26, .0021, .4, -60, 820], [190, 34, .0017, 2.1, 160, 1080], [300, 22, .0026, 4.3, -40, 640], [400, 18, .003, 1.2, 380, 1060]];
      BANDS.forEach(function (bd) {
        var yc = bd[0], amp = bd[1], fq = bd[2], ph = bd[3], xa = bd[4], xb = bd[5], j;
        for (j = 0; j < 90; j++) {
          var x0 = P.rnd(xa, xb - 120), L = P.rnd(120, 420), off = (P.R() + P.R() - 1) * 22, pts = [], m;
          for (m = 0; m <= 10; m++) { var x = x0 + L * m / 10; pts.push([x, yc + amp * Math.sin(x * fq + ph) + off + (m / 10) * (m / 10) * P.rnd(-6, 6)]); }
          if (P.R() < .25) { var e = pts[pts.length - 1]; pts.push([e[0] + 14, e[1] - 6 - P.rnd(0, 8)], [e[0] + 22, e[1] - 16 - P.rnd(0, 10)]); }
          P.stroke(pts, P.rnd(.8, 2.6), P.pick(['#ccd3d9', '#d6dbdf', '#dfe2e3', '#d9d6cf']), { a: P.rnd(.035, .085), beh: 5 });
        }
        for (j = 0; j < 14; j++) { var xd = P.rnd(xa, xb), yd = yc + amp * Math.sin(xd * fq + ph) + P.rnd(-10, 10); P.dab(xd, yd, P.rnd(60, 160) / E.asp, P.rnd(6, 14), P.rnd(-.05, .05), '#dce1e4', P.rnd(.04, .08)); }
      });
    };
  }
  function eHills(E) {
    return function (P) {
      var g = P.g(), B = E.base, x, k, L;
      var COL = [['#b7bfca', .62, .3]];
      for (L = 0; L < 1; L++) {
        var pts = []; for (x = -20; x <= 1020; x += 3) pts.push([x, eHill(E, x, L)]);
        var poly = pts.concat([[1020, B + 12], [-20, B + 12]]), c = COL[L], top = B - (L === 0 ? 50 : L === 1 ? 34 : 14);
        P.fill(poly, P.lg(0, top, 0, B + 12, [[0, c[0], c[1]], [.75, P.mix(c[0], '#e6e8e2', .3), c[1] * .8], [1, '#e8e9e3', c[2]]]), { smooth: false });
        g.save(); P.trace(g, poly, true, false); g.clip();
        if (L >= 1) for (k = 0; k < 90; k++) { x = P.rnd(-30, 1000); var ty = eHill(E, x, L), yy = ty + P.rnd(2, (B - ty) + 4), Lt = P.rnd(30, 120); P.stroke([[x, yy], [x + Lt * .5, yy - P.rnd(-.8, 1.2)], [x + Lt, yy + P.rnd(-.6, .6)]], P.rnd(.5, 1), L === 1 ? '#959e8b' : '#9c9a72', { a: P.rnd(.14, .3) }); }
        if (L >= 1) for (k = 0; k < (L === 1 ? 380 : 300); k++) { x = P.rnd(-10, 1010); var t2 = eHill(E, x, L), y2 = t2 + P.rnd(1, (B - t2) + 3); P.dab(x, y2, P.rnd(1, 2.6) / E.asp, P.rnd(.7, 1.6), 0, P.pick(L === 1 ? ['#8f9886', '#98a08e', '#87917f'] : ['#8e9579', '#98a083', '#868d72']), P.rnd(.3, .6)); }
        g.fillStyle = P.lg(0, B - 14, 0, B + 12, [[0, '#ecede7', 0], [1, '#ecede7', .5]]); g.fillRect(-20, B - 14, 1040, 26);
        g.restore();
        for (k = 0; k < 140; k++) { x = P.rnd(-10, 980); var tp = eHill(E, x, L); P.stroke([[x, tp + .6], [x + P.rnd(4, 14), eHill(E, x + 8, L) + .6]], P.rnd(.6, 1.4), '#f3ead6', { a: P.rnd(.12, .3) * (1 - x / 1000) }); }
        if (L < 2) for (k = 0; k < 50; k++) { var yh = B + P.rnd(-8, 6), xh = P.rnd(-60, 1000), Lh = P.rnd(80, 300); P.stroke([[xh, yh], [xh + Lh * .5, yh + P.rnd(-1, 1)], [xh + Lh, yh]], P.rnd(2, 5), '#f1f2ee', { a: P.rnd(.06, .14), beh: 5 }); }
      }
    };
  }
  // 地面:几层横贯画面的丘陵,远的灰绿、近的嫩绿带金;坡上一道道梯田与成片的橄榄林;小城那一层隆起一座平顶的土丘
  function eGround(E) {
    return function (P) {
      var g = P.g(), B = E.base, k, x;
      g.fillStyle = P.lg(0, B, 0, 1010, [[0, '#dcdcc9', .5], [.2, '#cfcca8', .62], [1, '#aaa47c', .84]]); g.fillRect(-20, B, 1040, 1030 - B);
      hill(P, E, E.l1, .22, false, EPAL);
      for (k = 0; k < 260; k++) { x = P.rnd(-10, 1010); var y1 = layerY(E, E.l1, x) + P.rnd(2, 26); P.dab(x, y1, P.rnd(1, 2.2) / E.asp, P.rnd(.6, 1.3), 0, P.pick(['#9aa18c', '#a3a994', '#929a85']), P.rnd(.3, .55)); }
      hill(P, E, E.l2, .45, false, { near: EPAL.near, far: EPAL.far, side: EPAL.side, slope: EPAL.slope, st: EPAL.st, rim: EPAL.rim, gr: EPAL.gr, grRim: EPAL.grRim, terr: 4 });
      fields(P, E, E.l2, 9, 31);
      for (k = 0; k < 360; k++) { x = P.rnd(-10, 1010); var y2 = layerY(E, E.l2, x) + P.rnd(3, 60); P.dab(x, y2, P.rnd(1.4, 3) / E.asp, P.rnd(.9, 1.8), 0, P.pick(['#8e977f', '#98a08a', '#87907a', '#a3a993']), P.rnd(.35, .6)); }
    };
  }
  function eTell(E) { return function (P) { hill(P, E, E.tell, .62, false, { near: EPAL.near, far: EPAL.far, side: EPAL.side, slope: EPAL.slope, st: EPAL.st, rim: EPAL.rim, gr: EPAL.gr, grRim: EPAL.grRim, terr: 5 }); fields(P, E, E.tell, 7, 47); }; }
  // 坡上的田:顺着坡的一条条色块,夹在梯田之间
  function fields(P, E, L, n, seed) {
    var r = lcg(seed), k, j;
    for (k = 0; k < n; k++) {
      var x0 = r() * 1000, w = (60 + 160 * r()), d0 = 6 + 50 * r(), d1 = d0 + 8 + 16 * r(), col = ['#b9c286', '#c9b08a', '#d8c98a', '#a9b67a'][(r() * 4) | 0], top = [], bot = [];
      if (Math.abs(x0 - E.town.x) < E.town.w * .9 / E.asp && L === E.tell) continue;
      for (j = 0; j <= 12; j++) { var x = x0 + w * j / 12, ty = layerY(E, L, x); top.push([x, ty + d0]); bot.push([x, ty + d1]); }
      P.fill(top.concat(bot.reverse()), col, { a: .38 });
    }
  }
  // 近处的起伏:春草与零星的红银莲花
  function eFore(E) {
    return function (P) {
      var B = E.base, k;
      hill(P, E, E.fore, .95, false, EPAL);
      for (k = 0; k < 110; k++) { var x = P.rnd(0, 1000), ty = layerY(E, E.fore, x), y5 = ty + Math.pow(P.R(), .9) * (1040 - ty), s5 = .6 + 2.2 * (y5 - B) / (1000 - B); P.dab(x, y5, s5 / E.asp, s5 * .8, 0, P.pick(['#c4584a', '#b94c42', '#cf6a55']), P.rnd(.55, .85)); }
    };
  }
  // 土路:从脚下弯上去,越远越窄;两道车辙、路边颜色略深;到城门前接上坡
  function roadAt(E, u) {
    var R = E.road, a = R[0], b = R[1], c = R[2], d = R[3], m = 1 - u;
    return [m * m * m * a[0] + 3 * m * m * u * b[0] + 3 * m * u * u * c[0] + u * u * u * d[0], m * m * m * a[1] + 3 * m * m * u * b[1] + 3 * m * u * u * c[1] + u * u * u * d[1]];
  }
  function eRoad(E) {
    return function (P) {
      var k, L = [], Rr = [], N = 60;
      for (k = 0; k <= N; k++) {
        var u = k / N, p = roadAt(E, u), q = roadAt(E, Math.min(1, u + .01)), o = roadAt(E, Math.max(0, u - .01)), tx = q[0] - o[0], ty = q[1] - o[1], tl = Math.hypot(tx * E.asp, ty) || 1;
        var wd = 3 + 54 * Math.pow(1 - u, 1.6), nx = -ty / tl * wd / E.asp, ny = tx * E.asp / tl * wd;
        L.push([p[0] + nx * .5, p[1] + ny * .5]); Rr.push([p[0] - nx * .5, p[1] - ny * .5]);
      }
      var poly = L.concat(Rr.slice().reverse());
      P.fill(poly, P.lg(0, E.road[3][1], 0, 1030, [[0, '#ece2cb', .85], [1, '#e8d9b8', .96]]), { smooth: false });
      P.stroke(L, 1.6, '#c3b28e', { a: .35 }); P.stroke(Rr, 1.6, '#b7a684', { a: .4 });
      [-.22, .2].forEach(function (f) { var rut = []; for (k = 0; k <= N; k++) rut.push([L[k][0] + (Rr[k][0] - L[k][0]) * (.5 + f), L[k][1] + (Rr[k][1] - L[k][1]) * (.5 + f)]); P.stroke(rut, 1.2, '#cbb893', { a: .35 }); });
      for (k = 0; k < 500; k++) { var u2 = Math.pow(P.R(), .7), p2 = roadAt(E, u2), w2 = (3 + 44 * Math.pow(1 - u2, 1.6)) * P.rnd(-.45, .45); P.dab(p2[0] + w2 / E.asp, p2[1] + P.rnd(-1, 1), P.rnd(.4, 1.4) * (1.3 - u2) / E.asp, P.rnd(.3, .8), 0, P.pick(['#d6c7a4', '#cdbd98', '#efe4cc']), P.rnd(.3, .6)); }
    };
  }
  // 小城:一座平顶的土丘,城墙沿丘顶围一圈,墙后挤着平顶的房子;城门朝着路,两座矮塔夹着一道黑的门洞;光从左边来,右面在阴里
  // 小城:土丘顶上一座古老的废城。城墙高低不齐,几处塌成豁口,墙面斑驳、有裂缝,墙头与墙脚长着草;墙后的房子只剩没顶的残壳;
  // 城门两座塔,一座顶上残缺,一座塌了一半;门洞的拱残破,一块落下的门楣斜躺在门前;墙脚与豁口下堆着碎石;城门边的泉
  function eTown(E) {
    return function (P) {
      var T = E.town, x0 = T.x - T.w / E.asp, x1 = T.x + T.w / E.asp, k, r = lcg(77), wallH = 26, wy = T.y, gx = E.gate[0];
      function stones(cx, cy, w, n, big) { for (var j = 0; j < n; j++) { var sx = cx + (r() - .5) * w, sy = cy + r() * 3, sz = (big || 1.4) * (.5 + r()); var q = [[sx - sz / E.asp, sy], [sx - sz * .6 / E.asp, sy - sz * .8], [sx + sz * .5 / E.asp, sy - sz * .9], [sx + sz / E.asp, sy - sz * .2], [sx + sz * .7 / E.asp, sy + .3]]; P.fill(q, P.pick(['#c7b796', '#b6a585', '#d1c2a2', '#a99877']), { a: .95, smooth: false }); P.stroke([q[3], q[4], q[0]], .4, '#76695a', { a: .4 }); } }
      // 墙后的残屋:没了顶,上沿参差,黑洞洞的门窗
      var houses = [];
      for (k = 0; k < 11; k++) { var hx = x0 + (x1 - x0) * (.08 + .84 * r()), hw = (7 + 9 * r()) / E.asp, hh = wallH * (.8 + .9 * r()); houses.push([hx, hh, hw, r()]); }
      houses.sort(function (a, b) { return a[1] - b[1]; });
      houses.forEach(function (h) {
        var hx = h[0], hh = h[1], hw = h[2], y0 = wy - wallH * .4, side = hw * .35, top = [], j;
        for (j = 0; j <= 6; j++) { var u = j / 6; top.push([hx - hw + 2 * hw * u, wy - hh * (.6 + .4 * Math.abs(Math.sin(u * 3 + h[3] * 9))) - (r() - .5) * 2]); }
        P.fill([[hx - hw, y0]].concat(top, [[hx + hw, y0]]), P.mix('#cfbf9e', '#dccdaf', h[3] * .5), { a: .97, smooth: false });
        var tr = top[top.length - 1];
        P.fill([[hx + hw, y0], tr, [hx + hw + side, tr[1] + 2], [hx + hw + side, y0 - 1.5]], '#9a8a71', { a: .97, smooth: false });
        P.fill([[hx - hw * .55, y0], [hx - hw * .55, y0 - hh * .45], [hx - hw * .15, y0 - hh * .45], [hx - hw * .15, y0]], '#54493f', { a: .85, smooth: false });
        if (h[3] > .35) P.fill([[hx + hw * .2, y0 - hh * .5], [hx + hw * .2, y0 - hh * .72], [hx + hw * .55, y0 - hh * .7], [hx + hw * .55, y0 - hh * .5]], '#5a4e44', { a: .8, smooth: false });
        P.stroke(top, .6, '#ece0c4', { a: .45 });
      });
      // 墙头:高低不齐,几处塌成豁口;城门两侧照常高
      var N = 96, tops = [], BR = [[.62, .06], [.86, .045], [.4, .03]];
      for (k = 0; k <= N; k++) {
        var u = k / N, x = x0 + (x1 - x0) * u, h = wallH * (.66 + .28 * P.fbm(u * 6.5 + 3.3) + .06 * Math.sin(u * 61));
        BR.forEach(function (b) { h *= 1 - .72 * Math.exp(-Math.pow((u - b[0]) / b[1], 2)); });
        if (u > .9) h *= 1 - (u - .9) / .1 * .7;
        if (Math.abs(x - gx) < 22 / E.asp) h = Math.max(h, wallH * .92);
        tops.push([x, wy - h - (k % 7 === 3 ? 1.6 : 0)]);
      }
      var front = tops.concat([[x1 + 4 / E.asp, wy + 1], [x0 - 2 / E.asp, wy + 1]]);
      P.fill(front, P.lg(x0, 0, x1, 0, [[0, '#d4c4a2', 1], [.55, '#c3b291', 1], [1, '#a8977a', 1]]), { a: .98, smooth: false });
      var g = P.g(); g.save(); P.trace(g, front, true, false); g.clip();
      for (k = 0; k < 5; k++) { var cy = wy - wallH * (k + 1) / 6; for (var sgm = 0; sgm < 6; sgm++) { var sx0 = P.rnd(x0, x1), sl = P.rnd(10, 40) / E.asp; P.stroke([[sx0, cy], [sx0 + sl, cy + P.rnd(-.4, .4)]], .5, '#a29175', { a: .32 }); } }
      for (k = 0; k < 70; k++) { var stx = P.rnd(x0, x1), sty = wy - wallH * P.rnd(.3, 1); P.stroke([[stx, sty], [stx + P.rnd(-.3, .3) / E.asp, sty + P.rnd(4, 14)]], P.rnd(.8, 2.2), P.pick(['#9a8a71', '#8f8068', '#a7987d']), { a: P.rnd(.16, .32) }); }
      for (k = 0; k < 40; k++) P.dab(P.rnd(x0, x1), wy - wallH * P.rnd(.05, .95), P.rnd(1, 4) / E.asp, P.rnd(.8, 2.5), 0, P.pick(['#b4a586', '#a59579', '#d9cbae']), P.rnd(.2, .45));
      for (k = 0; k < 5; k++) { var cx0 = P.rnd(x0 + 10 / E.asp, x1 - 10 / E.asp), cyy = wy - wallH * P.rnd(.4, .9), pts = [[cx0, cyy]]; for (var c2 = 0; c2 < 5; c2++) { var lp = pts[pts.length - 1]; pts.push([lp[0] + P.rnd(-1.5, 1.5) / E.asp, lp[1] + P.rnd(2, 4)]); } P.stroke(pts, .7, '#5e5246', { a: .55 }); }
      g.restore();
      P.stroke(tops, .9, '#ece2c8', { a: .6 });
      // 城门两座塔:左边一座顶上残缺,右边一座塌了一半
      var tw = 11 / E.asp, th = wallH + 16;
      [[gx - 17 / E.asp, 1], [gx + 17 / E.asp, .62]].forEach(function (tt, ti) {
        var cx = tt[0], hgt = th * tt[1], top = [];
        for (var j = 0; j <= 6; j++) { var u = j / 6; top.push([cx - tw + 2 * tw * u, wy - hgt * (ti ? 1 - .35 * u : 1 - .12 * Math.abs(Math.sin(u * 5))) - (j % 2 ? 2.2 : 0) * (ti ? .4 : 1)]); }
        P.fill([[cx - tw, wy + 1]].concat(top, [[cx + tw, wy + 1]]), P.lg(cx - tw, 0, cx + tw, 0, [[0, '#d9caab', 1], [.7, '#c6b594', 1], [1, '#ad9c7e', 1]]), { a: 1, smooth: false });
        var tr = top[top.length - 1];
        P.fill([[cx + tw, wy + 1], tr, [cx + tw * 1.45, tr[1] + 1.5], [cx + tw * 1.45, wy - .2]], '#9c8b70', { a: 1, smooth: false });
        P.stroke(top, .8, '#efe5cc', { a: .6 });
        for (var m = 0; m < 14; m++) P.stroke([[cx + P.rnd(-tw, tw), wy - hgt * P.rnd(.2, .9)], [cx + P.rnd(-tw, tw), wy - hgt * P.rnd(.1, .8)]], .5, '#9a8a71', { a: .2 });
        if (ti) stones(cx + tw * .6, wy + 1, tw * 3, 9, 2.2);
      });
      // 门洞:拱残破;一块落下的门楣斜躺在门前
      var dw = 7 / E.asp, dh = wallH * .8, arch = [[gx - dw, wy + 1], [gx - dw, wy - dh * .66]];
      for (k = 0; k <= 8; k++) { var a = Math.PI + k / 8 * Math.PI; arch.push([gx + Math.cos(a) * dw * (1 + (k % 3 === 1 ? .12 : 0)), wy - dh * .66 + Math.sin(a) * dh * (.34 + (k === 5 ? .12 : 0))]); }
      arch.push([gx + dw, wy + 1]);
      P.fill(arch, P.lg(0, wy - dh, 0, wy, [[0, '#4f443e', 1], [1, '#3f3632', 1]]), { a: 1, smooth: false });
      P.fill([[gx - dw * 1.5, wy + 2.5], [gx - dw * 1.3, wy - .5], [gx + dw * 1.2, wy + 1], [gx + dw * 1.1, wy + 3.6]], '#c9b998', { a: 1, smooth: false });
      P.stroke([[gx - dw * 1.5, wy + 2.5], [gx + dw * 1.1, wy + 3.6]], .6, '#6f6253', { a: .5 });
      // 墙脚与豁口下的碎石,墙头与墙脚的草
      stones((x0 + x1) / 2, wy + 1, x1 - x0, 46);
      BR.forEach(function (b) { stones(x0 + (x1 - x0) * b[0], wy + .5, (x1 - x0) * b[1] * 2.4, 12, 2); });
      stones(x1, wy + 1, 26 / E.asp, 10, 2.4);
      for (k = 0; k < 40; k++) blades(P, P.rnd(x0, x1), wy + P.rnd(0, 3), .14 + .12 * P.R(), 5, ['#9da36f', '#8c9462', '#aeae7a'], E.asp, 4);
      for (k = 0; k < 12; k++) { var tp = tops[(P.R() * tops.length) | 0]; blades(P, tp[0], tp[1] + .5, .08, 4, ['#9da36f', '#8c9462'], E.asp, 4); }
      for (k = 0; k < 2; k++) { var bx = x0 + (x1 - x0) * (.25 + .5 * k), by = tops[Math.round((bx - x0) / (x1 - x0) * N)][1]; for (var d = 0; d < 7; d++) P.dab(bx + P.rnd(-4, 4) / E.asp, by - P.rnd(0, 4), P.rnd(2, 3.5) / E.asp, P.rnd(1.5, 2.6), 0, P.pick(['#7f8a6a', '#6f7a5e', '#8b9474']), .9); }
      var sp = E.spring;
      P.fill(P.ellP(sp[0], sp[1], 9 / E.asp, 2.6, 0, 20), '#c0b292', { a: .95 });
      P.fill(P.ellP(sp[0], sp[1] - .3, 6.4 / E.asp, 1.7, 0, 20), '#7d8f91', { a: .95 });
      P.stroke([[sp[0] - 3.4 / E.asp, sp[1] - .9], [sp[0] + 1.2 / E.asp, sp[1] - 1.1]], .7, '#f4f2ea', { a: .9, beh: 3 });
      for (k = 0; k < 8; k++) blades(P, sp[0] + P.rnd(-10, 10) / E.asp, sp[1] + P.rnd(1, 3), .12, 5, ['#8c9462', '#9da36f'], E.asp, 4);
    };
  }
  // 橄榄树:几股扭着的干,树冠是一团团银绿的叶簇,朝光的上沿亮、下沿暗;影子落在右边
  function olive(P, E, x, y, s) {
    var k;
    P.fill(P.ellP(x + s * .32 / E.asp, y + s * .03, s * .48 / E.asp, s * .06, 0, 18), '#7b7a61', { a: .24 });
    P.stroke([[x, y], [x - s * .05 / E.asp, y - s * .18], [x + s * .03 / E.asp, y - s * .36]], s * .06 + .5, '#6d6152', { a: .92 });
    P.stroke([[x + s * .02 / E.asp, y], [x + s * .09 / E.asp, y - s * .2], [x + s * .05 / E.asp, y - s * .34]], s * .035 + .4, '#7a6d5c', { a: .85 });
    var cx = x, cy = y - s * .56, rx = s * .44 / E.asp, ry = s * .3;
    for (k = 0; k < 24; k++) { var a = P.rnd(0, 6.2832), rr = Math.sqrt(P.R()), bx = cx + Math.cos(a) * rx * rr * .85, by = cy + Math.sin(a) * ry * rr * .8; P.dab(bx, by, s * P.rnd(.1, .16) / E.asp, s * P.rnd(.07, .11), 0, P.pick(['#7f8a72', '#8a947c', '#768069', '#939c84']), .94); }
    for (k = 0; k < 10; k++) { var a2 = P.rnd(3.4, 5.4), bx2 = cx + Math.cos(a2) * rx * .8, by2 = cy + Math.sin(a2) * ry * .8; P.dab(bx2, by2, s * P.rnd(.06, .1) / E.asp, s * P.rnd(.04, .06), 0, '#cfd0b6', P.rnd(.45, .7)); }
    for (k = 0; k < 8; k++) { var a3 = P.rnd(.3, 2.6), bx3 = cx + Math.cos(a3) * rx * .75, by3 = cy + Math.sin(a3) * ry * .75; P.dab(bx3, by3, s * P.rnd(.07, .11) / E.asp, s * P.rnd(.04, .07), 0, '#5f6a5a', P.rnd(.5, .8)); }
  }
  function eOlives(E, near) {
    return function (P) {
      var r = lcg(near ? 19 : 23), k, B = E.base;
      if (near) { var xa = E.tall ? 60 : 80, xb = E.tall ? 940 : 955; olive(P, E, xa, layerY(E, E.fore, xa) + 70, 160); olive(P, E, xb, layerY(E, E.fore, xb) + 90, 130); return; }
      for (k = 0; k < 14; k++) { var u = .1 + .75 * r(), p = roadAt(E, u), side = r() < .5 ? -1 : 1, off = (16 + 26 * (1 - u)) * side / E.asp, sz = 10 + 34 * Math.pow(1 - u, 1.3); olive(P, E, p[0] + off * (1.6 + r()), p[1] + r() * 6, sz); }
      for (k = 0; k < 26; k++) { var x = r() * 1000, L = r() < .5 ? E.l2 : E.tell, y = layerY(E, L, x) + 6 + 40 * r(); if (Math.abs(x - E.town.x) < E.town.w * 1.1 / E.asp && L === E.tell && y < E.town.y + 30) continue; olive(P, E, x, y, (L === E.l2 ? 6 : 9) + 9 * r()); }
    };
  }
  // 一小群山羊:沿路往城门去,黑褐的居多,夹着几只白的;前头一只小的
  function eFlock(E) {
    return function (P) {
      var r = lcg(41), k;
      for (k = 0; k < 13; k++) {
        var u = .52 + .2 * r(), p = roadAt(E, u), wd = (3 + 44 * Math.pow(1 - u, 1.6)) * (r() - .5) * .7, x = p[0] + wd / E.asp, y = p[1] + (r() - .5) * 3, s = (1.6 + 2.2 * (1 - u)) * (k === 0 ? .6 : 1);
        var col = r() < .22 ? '#e9e1d4' : P.pick(['#4a3f3a', '#5a4b42', '#3f3633', '#76665a']), dir = r() < .7 ? 1 : -1;
        P.fill(P.ellP(x + s * 1.2 / E.asp, y + s * .9, s * 1.4 / E.asp, s * .3, 0, 12), '#7d7660', { a: .25 });
        for (var j = 0; j < 4; j++) P.stroke([[x + (j - 1.5) * s * .55 / E.asp, y], [x + (j - 1.5) * s * .55 / E.asp, y + s * .9]], .35 + s * .12, '#3d3431', { a: .8 });
        P.fill(P.ellP(x, y - s * .2, s * 1.15 / E.asp, s * .55, 0, 14), col, { a: .95 });
        P.fill(P.ellP(x + dir * s * 1.2 / E.asp, y - s * .7, s * .42 / E.asp, s * .32, dir * .4, 10), col, { a: .95 });
        P.stroke([[x - s * .9 / E.asp * dir, y - s * .55], [x + s * .4 / E.asp * dir, y - s * .72]], .3 + s * .1, '#fbf2e2', { a: .45 });
      }
    };
  }
  function eNear(E) {
    return function (P) {
      var B = E.base, k;
      for (k = 0; k < 44; k++) { var r = .72 + .28 * P.R(), y = B + r * (1000 - B) + 24; blades(P, P.rnd(-10, 1010), y, .5 + .5 * P.R(), 9 + Math.round(11 * P.R()), ['#9aa06c', '#aeae7a', '#8a915f', '#c0b989', '#7d8458', '#cbc496'], E.asp, 4); }
      for (k = 0; k < 26; k++) { var r2 = .7 + .3 * P.R(), x = P.rnd(0, 1000), y2 = B + r2 * (1000 - B) + 10, s = 2 + 3 * P.R(); P.stroke([[x, y2], [x + P.rnd(-1, 1) / E.asp, y2 - s * 3]], .5, '#7d8458', { a: .7 }); P.dab(x, y2 - s * 3, s / E.asp, s * .8, 0, P.pick(['#c4584a', '#d06a55', '#b94c42']), .9); P.dab(x, y2 - s * 3, s * .3 / E.asp, s * .25, 0, '#3e3330', .8); }
    };
  }
  function enaimScene() {
    return function (S, P, V) {
      var E = enaim(V), B = E.base, T = E.town, scr = [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 32];
      S.add({ paint: eSky(E), box: [-20, 30, 1020, B + 12], moving: true, weight: .4, blur: 1.6, z: 0, raw: scr });
      S.add({ paint: eHills(E), box: [-20, B - 70, 1020, B + 14], moving: true, weight: .9, blur: .8, z: 1, raw: scr });
      S.add({ paint: eGround(E), box: [-20, B - 30, 1020, 1045], moving: true, weight: .75, blur: .8, z: 2, raw: scr });
      S.add({ paint: eTell(E), box: [-20, T.y - 10, 1020, 1045], moving: true, weight: .85, blur: .7, z: 2.5, raw: scr });
      S.add({ paint: eRoad(E), box: [-20, T.y - 10, 1020, 1045], moving: true, weight: 1, blur: .6, z: 3, raw: scr });
      S.add({ paint: eOlives(E, false), box: [-20, B - 40, 1020, 1045], moving: true, weight: 1.3, blur: .5, z: 3.5, raw: scr });
      S.add({ paint: eTown(E), box: [T.x - T.w * 1.5 / E.asp, T.y - 52, T.x + T.w * 1.5 / E.asp, T.y + 34], moving: true, weight: 2.2, blur: .4, z: 4, raw: scr });
      S.add({ paint: eFlock(E), box: [-20, B, 1020, 1045], moving: true, weight: 2, blur: .4, z: 5, raw: scr });
      S.add({ paint: eFore(E), box: [-20, E.fore.y0 - E.fore.amp * 1.4 - 10, 1020, 1045], moving: true, weight: .8, blur: .8, z: 5.5, raw: scr });
      S.add({ paint: eOlives(E, true), box: [-20, B + 40, 1020, 1045], moving: true, weight: 1.2, blur: .5, z: 6, raw: scr });
      S.add({ paint: eNear(E), box: [-20, B + (1000 - B) * .6, 1020, 1030], moving: true, weight: .9, blur: .5, z: 7, raw: scr });
      return function () {};
    };
  }
  function enaimAt(o) { var g = { lay: 'F', full: true, atmo: true, ambient: true, nobed: true, shed: false, sheen: .3, sheenD: [1.3, -.25], res: 1.6, fine: 1.45, areaFrac: .66, glow: [1, .93, .8], ground: ['#fbfaf6', '#141311'], dur: 2.8, sweep: { type: 'r', c: [.72, .6], spread: .7 }, still: 6, build: enaimScene() }; for (var k in o) g[k] = o[k]; return g; }
  ERA.push(enaimAt({ id: 'eend', cap: 'eend', sync: true }));
  ERA.push(enaimAt({ id: 'etym', cap: 'etym' }));

  /* ───────── 下载页:只有空中的细尘 ───────── */
  var DL = [{ id: 'dl', cap: 'dl', lay: 'F', vanish: true, atmo: true, nobed: true, ground: ['#fbfbfa', '#141312'] }];

  return { stage: stage, paint: PT.paint, scenes: { home: HOME, zikaron: ZIK, galeed: GAL, eravon: ERA, download: DL } };
})();
