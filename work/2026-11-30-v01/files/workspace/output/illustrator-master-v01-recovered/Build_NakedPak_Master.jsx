#target illustrator
/* Builds a NEW native AI from the recovered collection; never overwrites a file. */
(function () {
    var root = File($.fileName).parent;
    var manifestFile = File(root.fsName + '/manifest.json');
    if (!manifestFile.exists) { alert('Keep this script beside manifest.json and the assets folder.'); return; }
    manifestFile.encoding = 'UTF-8'; manifestFile.open('r');
    var data = eval('(' + manifestFile.read() + ')'); manifestFile.close();
    var target = File(root.fsName + '/NakedPak_Recovered_Artwork_Master_v01.ai');
    var n = 2;
    while (target.exists) { target = File(root.fsName + '/NakedPak_Recovered_Artwork_Master_v01_' + n++ + '.ai'); }
    var previous = app.userInteractionLevel;
    app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
    var doc = null, log = [];
    function color(r,g,b) { var c = new RGBColor(); c.red=r; c.green=g; c.blue=b; return c; }
    function text(layer, content, x, y, size, bold) {
        var t = layer.textFrames.add(); t.contents=content; t.position=[x,y];
        t.textRange.characterAttributes.size=size;
        t.textRange.characterAttributes.fillColor=color(30,30,30);
        try { t.textRange.characterAttributes.textFont = app.textFonts.getByName(bold?'Arial-BoldMT':'ArialMT'); } catch(e) {}
        return t;
    }
    function wrap(s,limit) { var words=s.split(' '),lines=[],line=''; for(var k=0;k<words.length;k++){if(line.length+words[k].length>limit){lines.push(line);line='';}line+=(line?' ':'')+words[k];}if(line)lines.push(line);return lines.join('\r'); }
    function vector(file, group, rect, ox, oy) {
        var temp = app.open(file), originals=[];
        for (var k=0;k<temp.pageItems.length;k++) {
            var p=temp.pageItems[k];
            if(p.parent.typename==='Layer') originals.push(p);
        }
        for(var j=originals.length-1;j>=0;j--) { try {originals[j].locked=false;originals[j].duplicate(group,ElementPlacement.PLACEATEND);}catch(e){throw new Error('Vector item import: '+e);} }
        temp.close(SaveOptions.DONOTSAVECHANGES);doc.activate();
        var b=group.visibleBounds,w=b[2]-b[0],h=b[1]-b[3];
        if(w<=0||h<=0)throw new Error('Empty vector group');
        var s=Math.min((rect[2]-rect[0])/w,(rect[3]-rect[1])/h)*100;
        group.resize(s,s,true,true,true,true,s,Transformation.TOPLEFT);
        group.position=[ox+rect[0]+((rect[2]-rect[0])-group.width)/2,oy-rect[1]-((rect[3]-rect[1])-group.height)/2];
    }
    try {
        for(var i=0;i<data.artboards.length;i++) for(var j=0;j<data.artboards[i].assets.length;j++) {
            var check=File(root.fsName+'/'+data.artboards[i].assets[j].file);if(!check.exists)throw new Error('Missing source: '+check.fsName);
        }
        doc=app.documents.add(DocumentColorSpace.RGB,1600,1200);
        doc.rulerUnits=RulerUnits.Points;
        for(var i=0;i<data.artboards.length;i++) {
            var board=data.artboards[i],ox=board.origin[0],oy=board.origin[1];
            var ab=i===0?doc.artboards[0]:doc.artboards.add([ox,oy,ox+board.width,oy-board.height]);
            ab.artboardRect=[ox,oy,ox+board.width,oy-board.height];
            ab.name=('0'+board.number).slice(-2)+' / '+board.direction;
            var layer=doc.layers.add();layer.name=ab.name;
            var labels=layer.layers.add();labels.name='Labels and provenance';
            text(labels,'NAKEDPAK / RECOVERED WORKING COLLECTION / '+board.number,ox+48,oy-34,12,true);
            text(labels,board.direction,ox+48,oy-63,36,true);
            text(labels,'Source recovery incomplete. See SOURCE_GAPS.md. Renders embedded; source constructions editable.',ox+48,oy-110,11,false);
            var stageLayers={};
            for(var h=0;h<board.headings.length;h++) {
                var head=board.headings[h];var stage=layer.layers.add();stage.name=head.text;stageLayers[head.text]=stage;
                text(labels,head.text,ox+48,oy-head.y+13,13,true);
            }
            for(var j=0;j<board.assets.length;j++) {
                var a=board.assets[j],stage=stageLayers[a.round],g=stage.groupItems.add();g.name=a.id+' / '+a.label;
                g.note='Source: '+a.source+'\nSHA256: '+a.sha256+'\n'+a.notes;
                var file=File(root.fsName+'/'+a.file),r=a.placed_rect;
                if(a.type==='vector')vector(file,g,r,ox,oy);
                else {
                    var p=g.placedItems.add();p.file=file;p.width=r[2]-r[0];p.height=r[3]-r[1];p.position=[ox+r[0],oy-r[1]];p.name=a.id+' / embedded render';p.embed();
                }
                var c=a.cell;
                text(labels,a.id+' / '+(a.type==='vector'?'EDITABLE VECTOR':'EMBEDDED RENDER'),ox+c[0],oy-c[1]-c[3]+41,9,true);
                text(labels,wrap(a.label,54),ox+c[0],oy-c[1]-c[3]+27,10,false);
            }
            labels.locked=true;
            log.push(ab.name+' | '+board.assets.length+' assets');
        }
        for(var k=doc.layers.length-1;k>=0;k--)if(doc.layers[k].pageItems.length===0&&doc.layers[k].layers.length===0)doc.layers[k].remove();
        if(doc.placedItems.length!==0)throw new Error('Unexpected external image links remain: '+doc.placedItems.length);
        var options=new IllustratorSaveOptions();options.pdfCompatible=true;options.compressed=true;options.embedLinkedFiles=true;
        doc.saveAs(target,options);
        var logFile=File(root.fsName+'/Illustrator_build_log.txt');logFile.encoding='UTF-8';logFile.open('w');
        logFile.write('Saved '+target.fsName+'\nArtboards: '+doc.artboards.length+'\nEmbedded raster items: '+doc.rasterItems.length+'\nExternal links: '+doc.placedItems.length+'\n'+log.join('\n'));logFile.close();
        doc.artboards.setActiveArtboardIndex(0);app.executeMenuCommand('fitall');
        alert('Saved '+target.name+'\n'+doc.artboards.length+' artboards. All available renders embedded.\nThis is the recovered collection; newer source archives are still missing.');
    } catch(e) { alert('Build stopped: '+e+'\nThe original source files have not been changed.'); }
    finally { app.userInteractionLevel=previous; }
})();
