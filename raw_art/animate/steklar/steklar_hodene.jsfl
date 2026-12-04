// Real Life: стъкларят ходи (страничен изглед, гледа наляво) - анимация с части и стави (Claude, 04.12.2026).
// Пуска се в Adobe Animate: Commands > Run Command... и избери този файл.
// Прави steklar_hodene.fla (може да се поправя на ръка) и steklar_hodene.png (лист с 8 кадъра) + .json.
var FOLDER = "file:///C|/Users/user/Downloads/animate_steklar/";
var W = 292, H = 800, OX = 60, OY = 20, FRAMES = 8;   // OX, OY: място около героя, за да не излизат стъпалата
// части: име на слоя, файл, става (px, py), с колко градуса се люлее
var PARTS = [
    {name: "krak_zaden", file: "leg_far.png", px: 105, py: 440, angle: -18},
    {name: "krak_preden", file: "leg.png", px: 105, py: 440, angle: 18},
    {name: "tyalo", file: "body.png", px: 86, py: 440, angle: 0},
    {name: "raka", file: "arm.png", px: 122, py: 155, angle: -14}
];

var doc = fl.createDocument();
doc.width = W; doc.height = H; doc.frameRate = 10;
var lib = doc.library;
lib.addNewItem("movie clip", "hodene");
lib.editItem("hodene");
var tl = doc.getTimeline();

for (var i = 0; i < PARTS.length; i++) {
    var p = PARTS[i];
    doc.importFile(FOLDER + p.file, true);
    var bi = lib.findItemIndex(p.file);
    lib.items[bi].allowSmoothing = true;
    if (i == 0) { tl.layers[0].name = p.name; } else { tl.addNewLayer(p.name, "normal", true); }
    var li = tl.findLayerIndex(p.name)[0];
    tl.setSelectedLayers(li);
    tl.currentLayer = li;
    tl.currentFrame = 0;
    lib.addItemToDocument({x: 0, y: 0}, p.file);
    for (var k = 1; k < FRAMES; k++) { tl.currentFrame = k; tl.insertKeyframe(k); }
}

function place(el, angle, px, py, dy) {
    var r = angle * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
    // въртене около ставата (px, py), после повдигане dy
    el.matrix = {a: c, b: s, c: -s, d: c, tx: OX + px - c * px + s * py, ty: OY + py - s * px - c * py + dy};
}

for (var k = 0; k < FRAMES; k++) {
    var t = 2 * Math.PI * k / FRAMES;
    var dy = -6 * (1 - Math.abs(Math.sin(t)));          // при разминаване на краката тялото е най-високо
    for (var i = 0; i < PARTS.length; i++) {
        var p = PARTS[i];
        var li = tl.findLayerIndex(p.name)[0];
        var el = tl.layers[li].frames[k].elements[0];
        place(el, p.angle * Math.sin(t), p.px, p.py, dy);
    }
}
doc.exitEditMode();
lib.addItemToDocument({x: 0, y: 0}, "hodene");

fl.saveDocument(doc, FOLDER + "steklar_hodene.fla");

var exp = new SpriteSheetExporter();
exp.addSymbol(lib.items[lib.findItemIndex("hodene")]);
exp.layoutFormat = "JSON";
exp.algorithm = "basic";
exp.allowRotate = false;
exp.allowTrimming = false;
exp.borderPadding = 0;
exp.shapePadding = 0;
exp.exportSpriteSheet(FOLDER + "steklar_hodene", {format: "png", bitDepth: 32, backgroundColor: "#00000000"});
fl.trace("Готово: steklar_hodene.fla и steklar_hodene.png");
