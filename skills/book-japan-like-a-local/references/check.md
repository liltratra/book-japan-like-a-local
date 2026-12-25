# 离线复核

从 Skill 根目录运行 `python3 scripts/check.py < 临时记录.json`，Python 3.9+ 标准库。也可将 JSON 直接送入标准输入。没有 Python 时逐项人工计算。无需账号、网络、API key。不要传个人信息或私密链接。

- 顶层 start、end 为 YYYY-MM-DD，people 为正整数，可选 cap_pp 为每人总预算（日元），rows 为数组。多天逐日列出，空数组不证明无位。
- 每行必填 branch 分店、channel 实际引擎及费率路径、day、people、plan 套餐及座席、source 公开 HTTPS 地址、checked 含 +09:00 的 ISO 时间、proof 现场依据、state。可选 time 为 HH:MM。
- state 取 selectable、no_online、request、blocked、manual 或 unknown。只有可见的即时库存且人数已核实才可用 selectable，同时填 time、party_verified=true。仅在区域、时间窗、评分、餐次等需求均已核实时填 fits=true。TableCheck 默认 manual。自营入口外跳用真实引擎。重复组合只保留最新一次，另记前次核对时间。
- meal_pp 为含税每人餐费，extra_total 为全桌其他强制消费，fee_pp 为每人平台费，均为非负整数日元。未知用 null，只有已证实免费才填 0。按单收取的系统费、混合儿童价或非均价手动比较，不能套用均价排序。可另附 prepay、hold、cancel、fee_source 等说明，原样返回。预付抵扣、冻结、取消罚金不加入正常总价。
- 读 result，保留原始 state 仅作追溯。脚本按免手续费优先排序，金额缺项 total 为 null。超过 5 分钟标 recheck（本地保守提示，非平台承诺）。verify 需补证，outside 超预算。脚本不能证明来源真实性、自动匹配分店或判断条款。始终在交接前重新查位。

官网内嵌时 channel 必须写出 TableCheck 等实际提供方。fee_pp=0 必须附 fee_source 公开链接及 fee_proof 明确免收的依据。历史回放在顶层加 historical=true，强制旧空位降为 recheck。
