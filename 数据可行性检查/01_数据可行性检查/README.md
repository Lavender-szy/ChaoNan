# 上海调价研究｜样页可行性检查
核查日 2026-12-16。报告在 report，10组 PNG/PDF 在 figure。未取得连续全量网页。英文列见下方。以本目录为运行位置，原项目未改。

## 复算
Python 3.11+，安装 pandas numpy scipy matplotlib requests beautifulsoup4 python-docx。依次运行：

```
python src/check.py
python src/summary.py
python plot/charts.py
node src/book.cjs
python src/report.py
```

check 自动调用 audit。summary 输出简化样本，Excel 用含 @oai/artifact-tool 的 Node 环境。报告脚本是本次固定快照，数据更新后须重写解读。无随机抽样。图表需微软雅黑。原项目在上两级六章目录，运行 python 跨章核对.py。2026年期望122日，完整22行，简化1328行。

## 来源与缺口
- [奉贤目录](https://www.fengxian.gov.cn/fgw/jbsj/index.html) 与上海市政府转载。data/raw/fengxian 是网页检索的目标行摘录，每个元素为 URL 和文本数组，非完整网页。logs/网页.csv 记匹配数，0 代表未取到目标行，不代表缺价。直连 TLS EOF / HTTP 502，历史检索按年月与商品名，另补6月，非穷尽；无2023匹配页。src/collect.py fx 为联网补采工具，分页命名待官网恢复后验证，需在副本中使用。原始行保留重复来源，按日期、网点、商品去重，价格冲突排除；重复含转载。 
- [江桥示例](https://s.askci.com/data/price/170020/2025-01-02/2)、[白条猪示例](https://s.askci.com/data/price/130010/2025-01-02)。python src/collect.py 2025-01-02 可按日期补查；20250102.html 与170020同日为重复验证，勿重复计数。data/raw/原项目 的日报逐行附来源。
- [叮咚数据卡](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K) 及 [100行样本](https://datasets-server.huggingface.co/first-rows?dataset=Dingdong-Inc/FreshRetailNet-50K&config=default&split=train)，Dingdong-Inc，CC BY 4.0。未取得城市商品映射，未做跨库拼接。关联论文、代码库未穷尽核查。其他渠道沿用前期调查：[上海统计年鉴](https://tjj.sh.gov.cn/tjnj/tjnj2025.htm)、[马当菜场](https://www.shanghai.gov.cn/sjbmkf/20240902/56c5b79618644e84938a9e36ab038160.html)、[竞赛](https://www.mcm.edu.cn/html_cn/node/c74d72127066f510a5723a94b5323a26.html)，均未取得可关联上海门店流水。原始网页材料仅供内部核验，对外提交前核共享权。

## 字典
date 表题日，published 页面日期（可空），target 下一观察日，site 原始网点名作临时ID，food 原始商品名，type 初步业态，raw 原值，missing 无效数值标志，url 页面。R 网点原表数值（规格、单位未核实，未强行换算），M 当天排除本点的其他网点中位数，W 批发元/斤。r m w 为对应变化百分数，gap 为100×(R/M−1)，D 最近观察调价距今天数，F 过去含本期10期变价率，lag_w 为滞后批发变化，change/down 为下期调价/下降标记，next_r/next_m 为下期变化。标签和未来值绝不能作特征。
样页缺率按122天网格计，含网点未出现。稳定点为有价率至少90%的描述子集，不能用全期筛选训练。最长平、持续期按观察期，不视为真实库存天数。日历只近似工作日。简化表未经发布时点过滤，不能视为可部署样本。按日文件以起点计，事件表以目标日切分。EPV不校正聚类，分离初筛仅看数值和秩。未开展完整面板依赖检验、全量补采或正式策略检验。
