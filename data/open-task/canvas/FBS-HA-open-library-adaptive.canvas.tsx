import { H1, H2, Stack, Table, Text } from "cursor/canvas";

const means = [
  ["窄通道", "17.33", "17.67", "+0.33"],
  ["宽通道", "16.67", "18.33", "+1.67"],
];

const pairs = [
  ["P1", "18.0 → 18.5", "13.5 → 18.5"],
  ["P2", "17.0 → 18.0", "17.5 → 18.5"],
  ["P3", "17.0 → 16.5", "19.0 → 18.0"],
];

export default function AdaptiveLibraryExperiment() {
  return (
    <main style={{ maxWidth: 920, padding: 24, margin: "0 auto" }}>
      <Stack gap={18}>
        <header>
          <H1>开放题的连续改约与决策压力</H1>
          <Text><strong>12 份中有 10 份通过全部结构化检查。宽通道通用版 P1 的备用合同不可达，第二天还多算了一个待改约的人。</strong></Text>
          <Text tone="secondary">2026 年 11 月 29 日 · 用户 API 返回 gpt-6.2-sol · 三份初稿 · 每种组合一次修订</Text>
        </header>
        <section>
          <H2>可以核对的故障</H2>
          <Text><strong>P1 宽通道通用版。</strong>首日改约 2 人，次日兑现 1 人，最后仍登记 2 人待改约。它还规定常规方案签不起就改签紧缩案。两套方案分别需 38,000 元及 125 小时、50,000 元及 160 小时，按这条切换规则无法启用紧缩案。两次盲评都指出了这两个问题。</Text>
          <Text><strong>P3 窄通道专用版。</strong>组合内已列备用回执桥，结构化表格的额外预算及工时又列了同一笔 8,000 元和 30 小时。正文写明只计一次。机器复算因此报出两套资源账不一致。</Text>
          <Text>12 份都把历史回执演练的保守效果差算成 −10 至 +35 个百分点，并在重点服务受损触线时暂停全市扩展。372 项检查中 367 项通过。</Text>
        </section>
        <section>
          <H2>匿名盲评均分，满分 20</H2>
          <Table headers={["资料通道", "通用反馈", "专用反馈", "增幅"]} rows={means} striped />
          <Table headers={["初稿", "窄通道从通用到专用", "宽通道从通用到专用"]} rows={pairs} striped />
          <Text>两条通道的平均增量相差约 1.33 分，主要由 P1 驱动。P2 两条通道增量相同，P3 的两条通道都略降。</Text>
          <Text tone="secondary" size="small">两次匿名评分来自同一 API 模型。窄通道使用三条事先冻结的摘要，每条不超过 185 字符。结果基于每份初稿每种组合一次修订，宽通道通用组的合同切换问题来自阅读方案与盲评。</Text>
        </section>
      </Stack>
    </main>
  );
}