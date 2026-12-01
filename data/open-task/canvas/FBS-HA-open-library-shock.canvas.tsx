import { H1, H2, Stack, Table, Text } from "cursor/canvas";

const scores = [
  ["窄通道", "15.67", "16.17", "+0.50"],
  ["宽通道", "17.67", "17.83", "+0.17"],
];

const paired = [
  ["P1", "+1.0", "−1.0"],
  ["P2", "−0.5", "−0.5"],
  ["P3", "+1.0", "+2.0"],
];

export default function OpenDesignAppointmentShock() {
  return (
    <main style={{ maxWidth: 920, padding: 24, margin: "0 auto" }}>
      <Stack gap={18}>
        <header>
          <H1>开放题压力试验：预约发出后的突发减员</H1>
          <Text><strong>24 个应急窗口全部通过规定检查。P2 窄通道专用版的两套签约报价各少算了 2,000 元。</strong></Text>
          <Text tone="secondary">2026 年 11 月 29 日 · 六馆虚构试验 · 三份初稿 · 12 份修订</Text>
        </header>
        <section>
          <H2>应急窗口的可执行性</H2>
          <Text>第 8 周发出 5 份确认预约后临时减员，其中有 3 名重点读者。三种干预各剩 3、2、4 个服务名额，两套资源配置都要逐一兑现或改约。24 个窗口通过了共 144 项检查，包括重点读者优先、旧约结清和备用覆盖外的官方状态记为未知。</Text>
          <Text>96 项采购、预算和工时检查中有 94 项通过。P2 的常规组合加预备金需要 82,000 元，写成 80,000 元。紧缩方案实际需要 50,000 元，写成 48,000 元。若恰好只有方案所填金额，合同无法按计划签。两次盲评都指出了这处错误。</Text>
        </section>
        <section>
          <H2>两次匿名评分的均值，满分 20</H2>
          <Table headers={["通道", "通用反馈", "专用反馈", "分差"]} rows={scores} striped />
          <Text>本轮宽通道的两组均分均更高，两条通道的专用反馈平均增量相差 0.33 分。</Text>
        </section>
        <section>
          <H2>各初稿从通用到专用反馈的分差</H2>
          <Table headers={["初稿", "窄通道", "宽通道"]} rows={paired} striped />
          <Text>上一轮 P3 宽通道专用版的席位冲突这次未出现。新样本的应急窗口已经通过，常规招募的席位、持续恶化后的人员备援及推广阈值仍由盲评分别检查。</Text>
          <Text tone="secondary" size="small">每种条件各修订一次。每份方案由同一模型的两次独立调用匿名评分。窄通道阅读三条冻结摘要，本次摘要保留了关键窗口约束。</Text>
        </section>
      </Stack>
    </main>
  );
}