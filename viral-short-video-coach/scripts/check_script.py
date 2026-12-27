#!/usr/bin/env python3
"""机械检查短视频脚本规格（viral-short-video-coach）。

用法：
    python3 check_script.py <script-spec.json> [--min-score 16]

输入 JSON 字段见 assets/script-spec.example.json：
{
  "product_keywords": ["品牌名", "产品名"],
  "idea_proven": true,
  "hook": {
    "text": "前 2 秒的话",
    "seconds": 2.0,
    "types": ["curiosity"],
    "one_sentence": true,
    "share_test": true
  },
  "segments": ["hook", "problem", "story", "payoff"],
  "captions_all": true,
  "shots": [
    {"id": 1, "start": 0, "end": 2, "new_info": true}
  ],
  "score": 19,
  "red_lines": []
}

退出码：0 = 无阻断项（可能有警告）；1 = 有阻断项。
只做机械检查，不能替代人对内容质量与真实的判断。
"""

import argparse
import json
import sys


SEGMENT_ALIASES = {
    "hook": ("hook", "钩子"),
    "problem": ("problem", "问题"),
    "story": ("story", "故事"),
    "payoff": ("payoff", "回报", "结尾"),
}
ALLOWED_HOOK_TYPES = {"curiosity", "credential", "identity", "disbelief", "challenge"}


def as_str_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value if str(v).strip()]
    return [str(value)]


def check(spec, min_score=16.0):
    errors = []
    warnings = []

    if not isinstance(spec, dict):
        return ["输入不是 JSON 对象"], []

    hook = spec.get("hook")
    if not isinstance(hook, dict):
        errors.append("缺少 hook 对象（至少包含 text、seconds）")
        hook = {}

    text = str(hook.get("text", "")).strip()
    if not text:
        errors.append("缺少 hook.text")

    # 红线 1：前 2 秒出现产品名/品牌名
    for kw in as_str_list(spec.get("product_keywords")):
        kw = kw.strip()
        if kw and kw.lower() in text.lower():
            errors.append(f"红线：Hook 文本里出现产品/品牌词「{kw}」——前 2 秒不能以产品名开场")

    # 红线 2：Hook > 2 秒
    seconds = hook.get("seconds")
    try:
        seconds = float(seconds)
    except (TypeError, ValueError):
        errors.append("hook.seconds 缺失或不是数字")
    else:
        if seconds <= 0:
            errors.append("hook.seconds 必须 > 0")
        elif seconds > 2.0:
            errors.append(f"红线：Hook 时长 {seconds:g}s > 2s，需压缩到 2 秒内")

    # Hook 类型 / 可复述 / 分享测试
    types = as_str_list(hook.get("types"))
    if not types:
        warnings.append("未填写 hook.types（应为 curiosity / credential / identity / disbelief / challenge 之一或组合）")
    else:
        unknown = [t for t in types if t.lower() not in ALLOWED_HOOK_TYPES]
        if unknown:
            warnings.append("Hook 类型不在建议集合内：" + ", ".join(unknown))
    if hook.get("one_sentence") is False:
        warnings.append("one_sentence=false：Hook 不能一句话复述，考虑重写")
    if hook.get("share_test") is False:
        warnings.append("share_test=false：转发不能给分享者增光，考虑换角度")

    # 五段结构
    segments = [s.lower() for s in as_str_list(spec.get("segments"))]
    if not segments:
        errors.append("缺少 segments（应为 hook / problem / story / payoff）")
    else:
        for canonical, aliases in SEGMENT_ALIASES.items():
            if not any(any(alias in seg for alias in aliases) for seg in segments):
                errors.append(f"五段式缺段：{canonical}")

    # idea_proven
    if "idea_proven" in spec and spec.get("idea_proven") is not True:
        warnings.append("idea_proven 不是 true：确认选题（Idea）是不是已被验证的爆款方向")

    # 字幕
    if "captions_all" not in spec:
        warnings.append("未提供 captions_all（全片字幕应为 true）")
    elif spec.get("captions_all") is not True:
        errors.append("红线：captions_all 不是 true——必须全片字幕")

    # 镜头：每镜新信息 / 单镜过长
    shots = spec.get("shots")
    if not isinstance(shots, list) or not shots:
        warnings.append("未提供 shots（分镜列表），无法检查每镜新信息与镜头时长")
    else:
        for i, shot in enumerate(shots, 1):
            if not isinstance(shot, dict):
                warnings.append(f"shot #{i} 不是对象，已跳过")
                continue
            sid = shot.get("id", i)
            if shot.get("new_info") is False:
                errors.append(f"红线：shot #{sid} new_info=false——没有新信息的镜头要剪掉")
            try:
                start, end = float(shot.get("start")), float(shot.get("end"))
                if end - start > 3.0:
                    warnings.append(f"shot #{sid} 时长 {end - start:g}s > 3s，确认是否一个持续动作；否则拆镜")
            except (TypeError, ValueError):
                warnings.append(f"shot #{sid} 缺少 start/end 数字，无法检查镜头时长")

    # 红线列表
    red_lines = spec.get("red_lines") or []
    if red_lines:
        for item in as_str_list(red_lines):
            errors.append(f"红线：{item}")

    # 分数闸门
    score = spec.get("score")
    if score is None:
        warnings.append("未提供 score（10 项评分卡总分），无法执行 ≥16 的生成门槛")
    else:
        try:
            score = float(score)
        except (TypeError, ValueError):
            warnings.append("score 不是数字，已跳过")
        else:
            if score < min_score:
                errors.append(f"生成闸门：score {score:g} < {min_score:g}，先回炉改脚本，不进入视频生成")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="机械检查短视频脚本规格（viral-short-video-coach）")
    parser.add_argument("spec", nargs="?", help="script-spec.json 路径（可参考 assets/script-spec.example.json）")
    parser.add_argument("--min-score", type=float, default=16.0, help="生成门槛分数，默认 16")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    args = parser.parse_args()

    if not args.spec:
        parser.print_help()
        return 2

    try:
        with open(args.spec, "r", encoding="utf-8") as f:
            spec = json.load(f)
    except OSError as exc:
        print(f"读取失败：{exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"JSON 解析失败：{exc}", file=sys.stderr)
        return 2

    errors, warnings = check(spec, args.min_score)
    if args.json:
        print(json.dumps({"ok": not errors, "errors": errors, "warnings": warnings}, ensure_ascii=False, indent=2))
    else:
        print(f"check_script: {'PASS' if not errors else 'FAIL'}  （{len(errors)} 个阻断项，{len(warnings)} 个警告）")
        for e in errors:
            print(f"  FAIL: {e}")
        for w in warnings:
            print(f"  WARN: {w}")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())