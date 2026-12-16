const fs=require('fs'), els={}, document={querySelectorAll:()=>[],getElementById:id=>els[id]??={replaceChildren(){},add(){},style:{},pause(){}}},Option=function(){}
const js=fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0]
eval(fs.readFileSync('data.js','utf8')+js+`
for(const id of Object.keys(D.dates))for(const v of ['all','candidate','flagged','unflagged']){
 day.value=id;scope.value=v;show()
 if(rows.length)for(let b=0;b<3;b++){l=b;choose(rows.length-1);if(!fs.existsSync(audio.src)||!fs.existsSync($('spec').src))throw 'missing'}
}
console.log(D.events.length,'points and filters checked')`)
