import { H1, H2, Stack, Table, Text } from "cursor/canvas";

const conditionScores = [
  ["窄通道", 14.67, 18.67, "+4.00"],
  ["宽通道", 15.83, 18.33, "+2.50"],
];

const assignmentUnits = [
  ["窄＋通用", 3, 0, 0],
  ["窄＋专用", 0, 1, 2],
  ["宽＋通用", 1, 2, 0],
  ["宽＋专用", 0, 0, 3],
];

export default function OpenDesignExperiment() {
  return (
    <main style={{ maxWidth: 920, padding: 24, margin: "0 auto" }}>
      <Stack gap={18}>
        <header>
          <H1>开放式研究设计的通道与反馈对照</H1>
          <Text><strong>专用反馈提高了全部六个配对的平均盲评分，在窄通道下的增幅多 1.50 分。</strong></Text>
          <Text tone="secondary">2026 年 11 月 29 日 · 六分馆虚构现场试验 · 三份初稿 · 每种组合一次修订</Text>
        </header>
        <section>
          <H2>匿名评分，满分 20</H2>
          <Table headers={["资料通道", "通用反馈", "专用反馈", "专用反馈增幅"]} rows={conditionScores} striped />
          <Text>窄通道在三份初稿上分别提高 2.5、5.0 和 4.5 分。宽通道各提高 2.5 分。增幅主要来自因果识别、测量和决策规则。</Text>
          <Text tone="secondary" size="small">每份方案由同一模型的两次独立调用匿名评分。每组包含三个初稿，报告均值。所有方案通过四项采购、预算及工时检查。</Text>
        </section>
        <section>
          <H2>各方案的主要分配单位</H2>
          <Table headers={["组合", "分馆", "馆内时段", "读者／申请事项"]} rows={assignmentUnits} striped />
          <Text>全体方案选择多语与无障碍现场引导，加共同测量。专用反馈下，五份方案改用个人邀约随机分配。通用反馈下，方案都以分馆或时段为单位。</Text>
        </section>
        <section>
          <H2>P2 的窄通道配对</H2>
          <Text>专用反馈把分馆间对照改成同馆同周的时段随机，缓解只靠三对分馆比较的问题。方案保留首次分配，跟踪跨馆使用，把拒领码和失联纳入缺失界限，并用该界限决定何时扩大。盲评分从 13.5 提到 18.5。</Text>
          <Text tone="secondary" size="small">两种通道各用一次模型调用写修订。窄通道读三个负责人的固定交接摘要，宽通道读原始资料。三个初稿只采样一次，全部方案的干预选择相同。</Text>
        </section>
      </Stack>
    </main>
  );
}