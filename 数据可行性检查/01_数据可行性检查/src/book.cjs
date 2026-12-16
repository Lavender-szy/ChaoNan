const fs=require('fs'),path=require('path');
(async()=>{const {Workbook,SpreadsheetFile}=await import(require('url').pathToFileURL(require.resolve('@oai/artifact-tool',{paths:[path.dirname(process.execPath)]})).href);
const w=Workbook.create(),data=JSON.parse(fs.readFileSync('logs/tables.json','utf8'));
for(let name of ['评级','事件','敏感性','网点质量','诊断','按日','网点对照','批发抽查','窗口']){
let s=w.worksheets.add(name),a=data[name],n=a[0].length,r=s.getRangeByIndexes(0,0,a.length,n);r.values=a;r.format.columnWidth=15;s.getRangeByIndexes(0,0,1,n).format={fill:'#174660',font:{bold:true,color:'#FFFFFF'}};s.freezePanes.freezeRows(1);s.getRange('A:A').format.columnWidth=22;s.getRange('B:B').format.columnWidth=22;if(name==='评级')s.getRange('C:C').format.columnWidth=60;if(name==='批发抽查')s.getRange('B:B').format.columnWidth=52;if(name==='诊断')s.getRange('J:J').format.columnWidth=24}
await(await SpreadsheetFile.exportXlsx(w)).save('report/数据质量与可行性.xlsx')})()
