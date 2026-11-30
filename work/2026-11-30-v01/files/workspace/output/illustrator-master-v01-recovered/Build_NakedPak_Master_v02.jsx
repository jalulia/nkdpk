#target illustrator
/* Native recovery builder v02. Explicit local sources; no existing file or document is overwritten. */
(function () {
    var ROOT = 'source://workspace/output/illustrator-master-v01-recovered';
    var probe = (typeof NAKEDPAK_PROBE !== 'undefined' && NAKEDPAK_PROBE === true);
    var root = new Folder(ROOT), data, doc = null, temp = null, phase = 'preflight';
    var previousInteraction = app.userInteractionLevel, previousCoordinates = app.coordinateSystem;
    var before = [], imported = [], expected = [], start = new Date();
    for (var i = 0; i < app.documents.length; i++) before.push({ref:app.documents[i],name:app.documents[i].name,saved:app.documents[i].saved});
    var stem = probe ? 'NakedPak_Import_Probe_v02' : 'NakedPak_Recovered_Artwork_Master_v02';
    var target = new File(ROOT + '/' + stem + '.ai'), suffix = 2;
    while (target.exists || new Folder(ROOT + '/' + stem + '_reports').exists) {
        stem = (probe ? 'NakedPak_Import_Probe_v02_' : 'NakedPak_Recovered_Artwork_Master_v02_') + suffix++;
        target = new File(ROOT + '/' + stem + '.ai');
    }
    var reportDir = new Folder(ROOT + '/' + stem + '_reports');
    if (!reportDir.create()) throw new Error('Cannot create report folder: ' + reportDir.fsName);
    var stageDir = new Folder(reportDir.fsName + '/svg-imports'); stageDir.create();
    function encode(o) {
        if (o === null) return 'null';
        if (typeof o === 'string') return '"' + o.replace(/\\/g,'\\\\').replace(/"/g,'\\"').replace(/\r/g,'\\r').replace(/\n/g,'\\n').replace(/\t/g,'\\t') + '"';
        if (typeof o === 'number' || typeof o === 'boolean') return String(o);
        var parts=[], k;
        if (o instanceof Array) {for(k=0;k<o.length;k++)parts.push(encode(o[k]));return '['+parts.join(',')+']';}
        for(k in o)if(o.hasOwnProperty(k))parts.push(encode(k)+':'+encode(o[k]));
        return '{'+parts.join(',')+'}';
    }
    function write(name, o) {var f=new File(reportDir.fsName+'/'+name);f.encoding='UTF-8';if(!f.open('w'))throw new Error('Cannot write '+f.fsName);f.write(typeof o==='string'?o:encode(o));f.close();}
    function log(s) {var f=new File(reportDir.fsName+'/progress.txt');f.encoding='UTF-8';f.open('a');f.writeln(new Date().toString()+' | '+s);f.close();}
    function check(ok,s) {if(!ok)throw new Error(s);}
    function rgb(r,g,b) {var c=new RGBColor();c.red=r;c.green=g;c.blue=b;return c;}
    function text(layer,content,x,y,size,bold) {
        var t=layer.textFrames.add();t.contents=content;t.position=[x,y];
        t.textRange.characterAttributes.size=size;t.textRange.characterAttributes.fillColor=rgb(30,30,30);
        t.textRange.characterAttributes.textFont=app.textFonts.getByName(bold?'Arial-BoldMT':'ArialMT');return t;
    }
    function wrap(s,limit) {var words=s.split(' '),lines=[],line='';for(var k=0;k<words.length;k++){if(line.length+words[k].length>limit){lines.push(line);line='';}line+=(line?' ':'')+words[k];}if(line)lines.push(line);return lines.join('\r');}
    function walk(item,c) {
        var type=item.typename;
        if(type==='PathItem')c.paths++;
        else if(type==='CompoundPathItem'){for(var z=0;z<item.pathItems.length;z++)walk(item.pathItems[z],c);}
        else if(type==='RasterItem'){c.rasters++;if(!item.embedded)c.unembedded++;}
        else if(type==='PlacedItem')c.links++;
        else if(type==='TextFrame')c.text++;
        else if(type==='GroupItem'){for(var z=0;z<item.pageItems.length;z++)if(item.pageItems[z].parent===item)walk(item.pageItems[z],c);}
    }
    function counts(g) {var c={paths:0,rasters:0,links:0,unembedded:0,text:0};walk(g,c);return c;}
    function vector(file, group, a, ox, oy) {
        var staged=new File(stageDir.fsName+'/'+a.id+'.svg');
        file.encoding='UTF-8';check(file.open('r'),'Cannot read SVG '+a.id);var svg=file.read();file.close();
        // Illustrator requires SVG 1.1 namespaced image references, including data URIs.
        svg=svg.replace(/\shref=/g,' xlink:href=');
        if(svg.indexOf('xmlns:xlink=')<0)svg=svg.replace('<svg','<svg xmlns:xlink="http://www.w3.org/1999/xlink"');
        staged.encoding='UTF-8';check(staged.open('w'),'Cannot stage '+a.id);staged.write(svg);staged.close();
        try {
            temp=app.open(staged);var sr=temp.artboards[0].artboardRect;
            var sw=sr[2]-sr[0],sh=sr[1]-sr[3];
            check(Math.abs(sw/a.width-sh/a.height)<0.001,'SVG aspect mismatch: '+a.id);
            check(temp.placedItems.length===0,'SVG has unexpected external links: '+a.id);
            var originals=[];
            for(var k=0;k<temp.pageItems.length;k++)if(temp.pageItems[k].parent.typename==='Layer')originals.push(temp.pageItems[k]);
            check(originals.length>0,'Empty SVG '+a.id);
            var sourceGroup=temp.groupItems.add();
            for(var k=0;k<originals.length;k++){originals[k].locked=false;originals[k].move(sourceGroup,ElementPlacement.PLACEATEND);}
            var clip=sourceGroup.pathItems.rectangle(sr[1],sr[0],sw,sh);clip.filled=false;clip.stroked=false;clip.clipping=true;sourceGroup.clipped=true;
            var sourceBounds=sourceGroup.geometricBounds;
            doc.activate();
            var copied=sourceGroup.duplicate(group.layer,ElementPlacement.PLACEATEND);
            copied.move(group,ElementPlacement.PLACEATEND);copied.name='Editable source construction';
            temp.close(SaveOptions.DONOTSAVECHANGES);temp=null;doc.activate();
            var r=a.placed_rect,scale=(r[2]-r[0])/sw;
            check(Math.abs(scale-(r[3]-r[1])/sh)<0.001,'Placement aspect mismatch: '+a.id);
            copied.resize(scale*100,scale*100,true,true,true,true,scale*100,Transformation.TOPLEFT);
            var cb=copied.geometricBounds;
            copied.translate(ox+r[0]+(sourceBounds[0]-sr[0])*scale-cb[0],oy-r[1]+(sourceBounds[1]-sr[1])*scale-cb[1]);
        } finally {if(temp!==null){temp.close(SaveOptions.DONOTSAVECHANGES);temp=null;}doc.activate();}
    }
    function verify(stage) {
        var report={stage:stage,file:target.fsName,manifest:manifestFile.fsName,artboards:[],assets:[],totals:{artboards:doc.artboards.length,paths:doc.pathItems.length,rasters:doc.rasterItems.length,placed:doc.placedItems.length,text:doc.textFrames.length},preservedDocuments:[]};
        check(doc.artboards.length===data.artboards.length,'Wrong artboard count');check(doc.placedItems.length===0,'External links remain');
        for(var k=0;k<doc.rasterItems.length;k++)check(doc.rasterItems[k].embedded,'Unembedded raster at '+k);
        for(var k=0;k<data.artboards.length;k++) {
            var board=data.artboards[k],name=('0'+board.number).slice(-2)+' / '+board.direction,layer=doc.layers.getByName(name),ar=doc.artboards[k].artboardRect;
            check(doc.artboards[k].name===name,'Artboard name mismatch');check(Math.abs(ar[2]-ar[0]-board.width)<0.1&&Math.abs(ar[1]-ar[3]-board.height)<0.1,'Artboard dimensions mismatch');
            report.artboards.push({name:name,rect:ar,assets:board.assets.length,sublayers:layer.layers.length});
            for(var j=0;j<board.assets.length;j++) {
                var a=board.assets[j],sl=layer.layers.getByName(a.round),g=sl.groupItems.getByName(a.id+' / '+a.label),c=counts(g);
                check(c.links===0&&c.unembedded===0,'Asset link failure '+a.id);
                check(a.type==='raster'?c.rasters===1:c.paths>1,'Missing artwork '+a.id);
                check(g.note.indexOf(a.sha256)>=0,'Missing provenance '+a.id);
                report.assets.push({id:a.id,type:a.type,group:g.name,round:sl.name,counts:c,bounds:g.geometricBounds});
            }
        }
        for(var k=0;k<before.length;k++){var found=false;for(var j=0;j<app.documents.length;j++)if(app.documents[j]===before[k].ref)found=true;check(found,'Pre-existing document disappeared');check(before[k].ref.saved===before[k].saved,'Pre-existing document saved state changed');report.preservedDocuments.push({name:before[k].name,saved:before[k].saved});}
        report.assetCount=report.assets.length;report.scope='Recovered available collection. Newer source archives remain unavailable; see SOURCE_GAPS.md and audit-v02.';
        write(stage+'-report.json',report);return report;
    }
    try {
        var manifestFile=new File(ROOT+'/manifest-v03.json');
        manifestFile.encoding='UTF-8';check(manifestFile.open('r'),'Cannot read explicit manifest');data=eval('('+manifestFile.read()+')');manifestFile.close();
        if(probe) {
            var selected=[],wanted={A001:true,A203:true,A201:true,A198:true};
            for(var i=0;i<data.artboards.length;i++)for(var j=0;j<data.artboards[i].assets.length;j++){var a=data.artboards[i].assets[j];if(wanted[a.id])selected.push(a);}
            for(var i=0;i<selected.length;i++){var a=selected[i];a.round='Native import probe';a.cell=[48+i*382,178,358,420];var sc=Math.min(339/a.width,360/a.height),w=a.width*sc,h=a.height*sc;a.placed_rect=[48+i*382+(358-w)/2,178,48+i*382+(358+w)/2,178+h];}
            data.artboards=[{number:1,direction:'Native import probe',width:1600,height:650,origin:[0,0],headings:[{y:150,text:'Native import probe'}],assets:selected}];
        }
        for(var i=0;i<data.artboards.length;i++)for(var j=0;j<data.artboards[i].assets.length;j++){var a=data.artboards[i].assets[j];check(new File(ROOT+'/'+a.file).exists,'Missing source '+a.file);expected.push(a.id);}
        check(probe?expected.length===4:(expected.length===216&&data.artboards.length===28),'Incomplete audited manifest');
        app.userInteractionLevel=UserInteractionLevel.DONTDISPLAYALERTS;app.coordinateSystem=CoordinateSystem.DOCUMENTCOORDINATESYSTEM;
        doc=app.documents.add(DocumentColorSpace.RGB,1600,1200);doc.rulerUnits=RulerUnits.Points;
        // A single canvas translation keeps the original grid and all relative placements intact.
        var offset=probe?[0,650]:[-3350,4332];
        for(var i=0;i<data.artboards.length;i++) {
            var board=data.artboards[i],ox=board.origin[0]+offset[0],oy=board.origin[1]+offset[1];
            var ar=[ox,oy,ox+board.width,oy-board.height],ab=i===0?doc.artboards[0]:doc.artboards.add(ar);ab.artboardRect=ar;ab.name=('0'+board.number).slice(-2)+' / '+board.direction;
            var layer=doc.layers.add();layer.name=ab.name;
            var labels=layer.layers.add();labels.name='Labels and provenance';
            text(labels,'NAKEDPAK / RECOVERED WORKING COLLECTION / '+board.number,ox+48,oy-34,12,true);
            text(labels,board.direction,ox+48,oy-63,36,true);
            text(labels,'Source recovery incomplete. See SOURCE_GAPS.md. Renders embedded; source constructions editable.',ox+48,oy-110,11,false);
            var stageLayers={};
            for(var h=0;h<board.headings.length;h++){var head=board.headings[h],sl=layer.layers.add();sl.name=head.text;stageLayers[head.text]=sl;text(labels,head.text,ox+48,oy-head.y+13,13,true);}
            for(var j=0;j<board.assets.length;j++) {
                var a=board.assets[j];phase='import '+a.id;log(phase+' '+a.file);
                var sl=stageLayers[a.round];check(!!sl,'Missing round '+a.round);var g=sl.groupItems.add();g.name=a.id+' / '+a.label;g.note='Source: '+a.source+'\nSHA256: '+a.sha256+'\n'+a.notes;
                var f=new File(ROOT+'/'+a.file),r=a.placed_rect;
                if(a.type==='vector')vector(f,g,a,ox,oy);
                else {var p=doc.placedItems.add();p.file=f;p.move(g,ElementPlacement.PLACEATEND);p.width=r[2]-r[0];p.height=r[3]-r[1];p.position=[ox+r[0],oy-r[1]];p.name=a.id+' / embedded render';p.embed();}
                var c=counts(g);check(c.links===0&&c.unembedded===0,'Import link failure '+a.id);check(a.type==='raster'?c.rasters===1:c.paths>1,'Empty import '+a.id);imported.push(a.id);
                var cell=a.cell;text(labels,a.id+' / '+(a.type==='vector'?'EDITABLE VECTOR':'EMBEDDED RENDER'),ox+cell[0],oy-cell[1]-cell[3]+41,9,true);text(labels,wrap(a.label,54),ox+cell[0],oy-cell[1]-cell[3]+27,10,false);
            }
            phase='lock labels '+board.number;
            doc.layers.getByName(('0'+board.number).slice(-2)+' / '+board.direction).layers.getByName('Labels and provenance').locked=true;
            log('Finished '+board.number+' / '+board.direction);
        }
        for(var k=doc.layers.length-1;k>=0;k--)if(doc.layers[k].pageItems.length===0&&doc.layers[k].layers.length===0)doc.layers[k].remove();
        phase='assembly verification';var first=verify('assembly');
        phase='native save';log(phase);check(!target.exists,'Refusing existing destination');
        var opt=new IllustratorSaveOptions();opt.pdfCompatible=true;opt.compressed=true;opt.embedLinkedFiles=true;doc.saveAs(target,opt);
        check(target.exists&&target.length>0,'AI save missing');
        phase='native reopen';log(phase);doc.close(SaveOptions.DONOTSAVECHANGES);doc=null;doc=app.open(target);
        var second=verify('reopen');check(encode(first.totals)===encode(second.totals),'Counts changed after native reopen');
        doc.artboards.setActiveArtboardIndex(0);doc.selection=null;app.executeMenuCommand('fitall');
        write('COMPLETE.json',{file:target.fsName,assetCount:second.assetCount,totals:second.totals,offset:offset,elapsedSeconds:(new Date()-start)/1000});log('COMPLETE');
        alert('Verified native AI saved and reopened:\n'+target.fsName+'\n'+second.totals.artboards+' artboards; '+second.assetCount+' source assets; zero external links.\nNewer source archives remain unavailable.');
    } catch(e) {
        write('FAILED.json',{phase:phase,error:String(e),line:e.line||0,imported:imported});log('FAILED '+phase+': '+e);
        alert('NakedPak build stopped at '+phase+':\n'+e+'\nLine: '+e.line+'\nExisting documents and original sources were preserved.\nReport: '+reportDir.fsName);
    } finally {app.userInteractionLevel=previousInteraction;app.coordinateSystem=previousCoordinates;}
})();
