"""Generate Traditional Chinese slides and notes from the saved estimates."""
from pptx import Presentation
from pptx.util import Inches
from create_presentation import base_slide, add_text, add_bullets, NAVY
from present_mortgage import OUT, tables, estimate, diag


def summary(q, key):
    return estimate(q, key).replace("95% CI", "95% 信賴區間").replace(" to ", " 至 ")


def main():
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.33), Inches(7.5)
    sections = [
        ("美國房價如何隨利率變動？各州與全美有何差異？", [
            "Andy Chen｜碩士專題｜2026 年 12 月",
            "比較全國關聯、反應時間、七州差異與穩健性。",
        ]),
        ("資料與比較方式", [
            "全國月度分析使用 Case-Shiller 房價指數、FRED-MD 總體指標及 Freddie Mac 房貸利率。",
            "州別分析使用同一批次的 FHFA 季度房價指數，涵蓋全美及七州。",
            "利率變動以百分點計算。房價成長以對數百分點衡量。",
            "信賴區間考慮時間序列相關。州別分析也考慮同一季的跨州相關。",
        ]),
        ("第一題：三種利率與全國房價有何關聯？", [
            f"聯邦基金利率：{summary(1, 'Funds rate')}。",
            f"10 年期公債殖利率：{summary(1, '10-year yield')}。",
            f"30 年期房貸利率：{summary(1, 'Mortgage rate')}。",
            "三個模型使用相同的 454 個月。聯邦基金利率的估計接近零，公債殖利率和房貸利率與當期房價年增率呈正相關。",
        ]),
        ("第二題：在哪個時間點關聯較明顯？", [
            *[f"{h} 個月後：{summary(2, str(h))}。" for h in (6, 12, 18, 24)],
            "四個模型共用 432 個起始月份。12 與 24 個月的個別區間未跨零，但六組期限間的差異區間均跨零，無法確定哪個時間點的關聯最強。",
        ]),
        ("第三題：七州與全美相比有何差異？", [
            "比較各州房價年增率減去全美房價年增率後，這個差距與全國房貸利率變動的關聯。",
            *["　".join(f"{name}：{summary(3, code)}" for code, name in group)
              for group in [[("AZ", "亞利桑那州"), ("CA", "加州")],
                            [("FL", "佛州"), ("IL", "伊利諾州")],
                            [("NY", "紐約州"), ("OH", "俄亥俄州")],
                            [("TX", "德州")]]],
            f"共 156 季。整體檢定 p＝{diag['state_joint_p']:.3f}，未達 5% 顯著水準。全美指數包含這七州。",
        ]),
        ("第四題：改用其他規格後結果是否一致？", [
            f"完整樣本，房價年增率：{summary(4, 'Full sample')}。",
            f"2020 年 3 月前，房價年增率：{summary(4, 'Before March 2020')}。",
            f"相同月份，控制季節性的房價月增率：{summary(4, 'Monthly, seasonal controls')}。",
            f"同時納入兩項時，10 年期公債殖利率為 {summary(4, '10-year yield, holding spread fixed')}，房貸利差為 {summary(4, 'Mortgage spread, holding yield fixed')}。",
            "期間和房價成長算法改變後，房貸利率係數仍為正。房貸利差估計較不精確。",
        ]),
        ("結論與限制", [
            "當期關聯因利率指標而異。未來 12 與 24 個月的估計呈負相關，但無法確認穩定的反應時點。",
            "在目前的模型下，七州相對全美的差異沒有通過 5% 水準的整體檢定。",
            f"房價年增率的單根檢定 p＝{diag['adf_yoy_p']:.3f}。殘差亦顯示自相關及變異不均，結果應以觀察到的關聯解讀。",
        ]),
    ]
    for i, (heading, items) in enumerate(sections):
        slide = base_slide(deck, "", "")
        add_text(slide, .73, .66, 11.95, .8, heading, 29, NAVY, True, font="PingFang TC")
        box = add_bullets(slide, items, y=1.73, h=5.2, size=17 if i in (4, 5) else 21)
        for paragraph in box.text_frame.paragraphs:
            paragraph.font.name = "PingFang TC"
    deck.save(OUT / "master_project_presentation_zh-TW.pptx")
    extra = [
        "這次研究比較美國利率變動與房價成長的關聯，並檢查七個州相對全美的表現。",
        "我要說明的是，在全國使用月資料來比較不同利率和時間，在各州使用季資料，讓全美與各州的房價指數口徑一致。",
        "這一頁看的是以當期結尾的房價年增率。下一頁的模型則從當期開始，往未來衡量房價變化。",
        "估計值在部分期限呈負相關，但直接比較期限後，還無法判定哪個時間點的關聯最強。",
        "正係數表示房貸利率上升時，該州和全美的房價成長差距傾向擴大。整體檢定結果不足以判定七州相對全美的關聯有差異。",
        "月增率與年增率衡量的期間不同，所以這裡主要比較方向和不確定性。",
        "目前的分析支持的是關聯。利率和房價可能同時受到其他經濟因素影響。",
    ]
    notes = ["# 碩士專題繁體中文講稿"]
    for i, ((heading, items), speaking) in enumerate(zip(sections, extra), 1):
        notes += [f"## 第 {i} 頁　{heading}", speaking, *items]
    (OUT / "presentation_notes_zh-TW.md").write_text("\n\n".join(notes) + "\n")


if __name__ == "__main__":
    main()
