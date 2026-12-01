import { H1, H2, Stack, Table, Text } from "cursor/canvas";

const means = [
  ["窄通道", "16.33", "17.50", "+1.17"],
  ["宽通道", "18.33", "17.00", "−1.33"],
];
const paired = [
  ["P1", "15.5 → 18.5", "18.5 → 19.0"],
  ["P2", "16.5 → 16.5", "18.0 → 17.5"],
  ["P3", "17.0 → 17.5", "18.5 → 14.5"],
];

export default function OpenDesignPressure() {
  return (
    <main style={{ maxWidth: 920, padding: 24, margin: "0 auto" }}>
      <Stack gap={18}>
        <header>
          <H1>开放题在预算收紧和测量中断下的表现</H1>
          <Text><strong>专用反馈在两条资料通道上的评分变化方向相反。P3 宽通道出现了可以从方案正文核实的席位冲突。</strong></Text>
          <Text tone="secondary">2026 年 11 月 29 日 · 六馆虚构现场试验 · 12 份方案</Text>
        </header>
        <section>
          <H2>两次匿名评分的均值，满分 20</H2>
          <Table headers={["资料通道", "通用反馈", "专用反馈", "差值"]} rows={means} striped />
          <Text>三份初稿分别在四种条件下修订。窄通道读三个负责人各不超过 185 字符的摘要，宽通道读原资料。两条通道各用一次调用写方案。</Text>
        </section>
        <section>
          <H2>每份初稿从通用到专用反馈的变化</H2>
          <Table headers={["初稿", "窄通道", "宽通道"]} rows={paired} striped />
          <Text>P3 宽通道的专用版每场设 3 个席位，最多招 6 人，按整场抽签发预约。抽中的一场可能多发 3 个名额。两次盲评各自指出了这个问题，并指出同场缺少反向指派，无法照原文做场内分层比较。</Text>
        </section>
        <section>
          <H2>压力施加在执行和测量上</H2>
          <Text>方案须在第 2 周锁定常规或紧缩合同，处理第 6 至 8 周官方回执中断，在第 12 周完成决策。逐馆候时保护涵盖等候超过 20 分钟或未获助离队。紧缩时有方案保留陪办，也有方案改做多语提醒。12 份均通过采购、预算和工时的 96 项算术检查。</Text>
          <Text tone="secondary" size="small">每份方案由同一模型的两次独立调用匿名评分。每个组合只采样一次。P3 对宽通道的平均下降贡献最大。</Text>
        </section>
      </Stack>
    </main>
  );
}