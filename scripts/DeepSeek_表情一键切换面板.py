import bpy

ARM_NAME = "DeepSeek · 行走骨架"

EXPR_PRESETS = [
    ("expr_01_微笑",       "01 微笑"),
    ("expr_02_虎牙大笑",   "02 虎牙大笑"),
    ("expr_03_猫嘴得意",   "03 猫嘴得意"),
    ("expr_04_星星眼期待", "04 星星眼期待"),
    ("expr_05_鼓嘴生气",   "05 鼓嘴生气"),
    ("expr_06_委屈巴巴",   "06 委屈巴巴"),
    ("expr_07_调皮吐舌",   "07 调皮吐舌"),
    ("expr_08_破防尖叫",   "08 破防尖叫"),
    ("expr_09_思考发呆",   "09 思考发呆"),
    ("expr_10_无语半眼",   "10 无语半眼"),
    ("expr_11_嫌弃波浪",   "11 嫌弃波浪"),
    ("expr_12_尴尬裂开",   "12 尴尬裂开"),
    ("expr_13_元音A",      "13 元音 A"),
    ("expr_14_元音I",      "14 元音 I"),
    ("expr_15_元音U",      "15 元音 U"),
    ("expr_16_元音O",      "16 元音 O"),
]

QUICK_SLIDERS = [
    ("face_双眼眨眼", "双眼眨眼"),
    ("face_眨眼左",   "左眼眨眼"),
    ("face_眨眼右",   "右眼眨眼"),
    ("face_张嘴",     "张嘴"),
    ("face_吐舌",     "吐舌"),
    ("face_双虎牙",   "对称双虎牙"),
    ("face_脸红",     "柔光脸红"),
    ("eye_blank_stare", "思考发呆白眼"),
]

STYLE_SLIDERS = [
    ("face_唇色浓淡", "嘴唇气色浓淡 (默认0.44)"),
]

def _get_arm():
    return bpy.data.objects.get(ARM_NAME)

class DEEPSEEK_OT_set_expr_preset(bpy.types.Operator):
    bl_idname = "deepseek.set_expr_preset"
    bl_label = "切换表情预设"
    bl_options = {'REGISTER', 'UNDO'}

    prop_name: bpy.props.StringProperty(default="")

    def execute(self, context):
        arm = _get_arm()
        if not arm:
            self.report({'WARNING'}, f"未找到骨架 {ARM_NAME}")
            return {'CANCELLED'}
        for p, _ in EXPR_PRESETS:
            if p in arm:
                arm[p] = 0.0
        for p, _ in QUICK_SLIDERS:
            if p in arm:
                arm[p] = 0.0
        if self.prop_name and self.prop_name in arm:
            arm[self.prop_name] = 1.0
        arm.update_tag()
        context.view_layer.update()
        return {'FINISHED'}

class DEEPSEEK_OT_keyframe_expr(bpy.types.Operator):
    bl_idname = "deepseek.keyframe_expr"
    bl_label = "为当前表情插关键帧"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        arm = _get_arm()
        if not arm:
            return {'CANCELLED'}
        fr = context.scene.frame_current
        cnt = 0
        for p, _ in EXPR_PRESETS + QUICK_SLIDERS:
            if p in arm:
                arm.keyframe_insert(data_path=f'["{p}"]', frame=fr)
                cnt += 1
        self.report({'INFO'}, f"已在第 {fr} 帧为 {cnt} 个表情通道插入关键帧")
        return {'FINISHED'}

class DEEPSEEK_PT_expr_panel(bpy.types.Panel):
    bl_label = "DeepSeek 表情总控"
    bl_idname = "DEEPSEEK_PT_expr_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "DeepSeek 表情"

    def draw(self, context):
        layout = self.layout
        arm = _get_arm()
        if not arm:
            layout.label(text="未找到 DeepSeek 骨架", icon='ERROR')
            return

        row = layout.row(align=True)
        row.scale_y = 1.3
        op_rst = row.operator("deepseek.set_expr_preset", text="默认微笑（清零）", icon='LOOP_BACK')
        op_rst.prop_name = ""
        row.operator("deepseek.keyframe_expr", text="插入K帧", icon='KEY_HLT')

        box = layout.box()
        box.label(text="16 套完整表情（一键切换）", icon='MONKEY')
        grid = box.grid_flow(row_major=True, columns=2, even_columns=True, align=True)
        for prop_name, label in EXPR_PRESETS:
            active = (arm.get(prop_name, 0.0) > 0.5)
            op = grid.operator("deepseek.set_expr_preset", text=label, depress=active)
            op.prop_name = prop_name

        box2 = layout.box()
        box2.label(text="常用微调滑杆（可叠加混合）", icon='PREFERENCES')
        col = box2.column(align=True)
        for prop_name, label in QUICK_SLIDERS:
            if prop_name in arm:
                col.prop(arm, f'["{prop_name}"]', text=label, slider=True)
        col.separator()
        for prop_name, label in STYLE_SLIDERS:
            if prop_name in arm:
                col.prop(arm, f'["{prop_name}"]', text=label, slider=True)

        box3 = layout.box()
        box3.label(text="16 套表情强度混合滑杆", icon='ACTION')
        col3 = box3.column(align=True)
        for prop_name, label in EXPR_PRESETS:
            if prop_name in arm:
                col3.prop(arm, f'["{prop_name}"]', text=label, slider=True)

_CLASSES = (
    DEEPSEEK_OT_set_expr_preset,
    DEEPSEEK_OT_keyframe_expr,
    DEEPSEEK_PT_expr_panel,
)

def register():
    for cls in _CLASSES:
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(_CLASSES):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass

if __name__ == "__main__":
    register()
