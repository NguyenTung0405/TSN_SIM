// Màn "Kết quả chính": bốn câu hỏi mà mô phỏng trả lời, mỗi câu một con số và đường dẫn tới màn bằng chứng.
// Số trên thẻ do keyFindings() đọc lại từ cùng kết quả bộ giải mà các màn bằng chứng dùng; không có số viết sẵn.
import { html } from './draw.js';
import { keyFindings, tsnSweep, oracleRows, LIMITS } from './derive.js';

export function findingCards(ctx, compact) {
  const cards = keyFindings(ctx.proof || {});
  return html('div', { class: 'findings' + (compact ? ' compact' : '') },
    html('div', { class: 'fgrid' }, cards.map((c, i) => html('button', { type: 'button', class: 'fcard', 'data-id': c.id, onclick: () => ctx.goTo(c.to) },
      html('span', { class: 'fq' }, html('b', { text: String(i + 1) }), c.ask),
      html('span', { class: 'fbig ' + (c.tone || 'neutral'), text: c.big }),
      c.bigNote ? html('span', { class: 'fnote', text: c.bigNote }) : null,
      html('ul', {}, c.facts.slice(0, 2).map(f => html('li', { text: f }))),
      html('span', { class: 'fgo', text: 'Xem bằng chứng →' })))),
    html('div', { class: 'limits' }, html('span', { class: 'lhead', text: 'Phạm vi kết luận' }), LIMITS.map(t => html('span', { class: 'lchip', text: t }))));
}

export const SUMMARY_SCENE = {
  id: 'summary', ask: 'Mô phỏng này để làm gì?', src: 'mixed',
  title: () => 'Mô phỏng trả lời bốn câu hỏi về E-MIT ở phân khu tiếp cận giả định gắn với Tân Sơn Nhất',
  caption: () => 'Bấm một thẻ để tới màn có bằng chứng. Số trên thẻ được bộ giải tính lại mỗi lần mở trang.',
  detail: ({ proof }) => {
    const sw = proof && proof.sens && tsnSweep(proof.sens), o = proof && proof.oracle && oracleRows(proof.oracle);
    const stale = (sw && sw.stale) || (o && o.staleCount > 0 && !o.recheckOk);   // ca vét cạn mã cũ đã được tính lại và khớp thì không cảnh báo
    return 'Câu 1 dùng các ca kiểm bằng tay và ca của Huang. Câu 2 và 4 tính trực tiếp trên kịch bản tổng hợp E1, E2 (năng lực kỳ suy giảm 12, α = β = 1). '
      + `Câu 3 đọc bảng độ nhạy ${sw ? sw.n : ''} cấu hình và ${o ? o.rows.length : ''} ca vét cạn đã lưu; `
      + (stale ? 'cảnh báo: có bảng được tính bằng mã khác mã hiện tại. ' : 'cả hai được tính bằng đúng mã bộ giải hiện tại. ')
      + 'Kết luận chỉ đúng trong các giả định đã chọn; muốn đề xuất vận hành thực tế cần dữ liệu thực và đánh giá nghiệp vụ.';
  },
  mount(ctx, stage) {
    if (!ctx.proof) return;
    stage.appendChild(findingCards(ctx, false));
  },
};
