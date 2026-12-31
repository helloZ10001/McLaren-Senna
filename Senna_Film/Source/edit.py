"""Conform the editable 30 fps cut, using Blender's Video Editing template.
Blender 5.2: blender -b --factory-startup --app-template Video_Editing -P edit.py
"""
from pathlib import Path
import sys,json,argparse,os,bpy
if not bpy.app.background:raise RuntimeError('Use a separate background Blender process')
cli=argparse.ArgumentParser()
cli.add_argument('--partial',action='store_true',help='Check media as it arrives, without replacing the final edit')
cli.add_argument('--probe',type=Path,help='Folder for full-size test frames')
cli.add_argument('--audio-probe',type=Path,help='On review write a PCM mixdown from the actual saved edit')
cli.add_argument('--frames',default='55,336,755,1737,2617')
cli.add_argument('--review',action='store_true',help='Render review frames from an existing edit')
cli.add_argument('--show-text',action='store_true',help='Turn on the editorial subtitle channel in a review render')
args=cli.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
here=Path(__file__).resolve().parent
root=here.parent
project=root/'Project'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
timeline=read(here/'timeline.json')
overlay=read(project/'Graphics/index.json')
book=read(here/'captions.json')
ctx=bpy.context;s=ctx.scene;r=s.render
def screening():
    if not args.probe:return
    dest=args.probe.resolve();dest.mkdir(exist_ok=True,parents=True)
    if args.show_text:channels[8].mute=False
    r.image_settings.media_type='IMAGE'
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.compression=20
    r.resolution_percentage=100
    for i in map(int,args.frames.split(',')):
        s.frame_set(1+i)
        fn=dest/f'Edit_{i:04}.png';r.filepath=str(fn)
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        assert fn.is_file()
def say(*a):print('CUT',*a,flush=True)
def setup():
    s.name='P15 · 迈凯伦塞纳'
    r.resolution_x=3840;r.resolution_y=2160;r.resolution_percentage=100
    r.pixel_aspect_x=1;r.pixel_aspect_y=1
    r.fps=book['fps'];r.fps_base=1.
    s.frame_start=1;s.frame_end=book['frames']
    s.sync_mode='AUDIO_SYNC'
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=0.;s.view_settings.gamma=1.
    s.sequencer_colorspace_settings.name='sRGB'
    r.use_sequencer=True;r.dither_intensity=0.
    r.image_settings.media_type='VIDEO'
    r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
    r.ffmpeg.audio_codec='AAC';r.ffmpeg.audio_bitrate=320
    r.ffmpeg.audio_mixrate=48000;r.ffmpeg.audio_channels='STEREO'
    r.ffmpeg.gopsize=60;r.ffmpeg.constant_rate_factor='CUSTOM'
    r.ffmpeg.custom_constant_rate_factor=8
    r.ffmpeg.ffmpeg_preset='BEST'
    r.filepath='//Exports/P15_Edit';r.use_file_extension=True
    ed.use_prefetch=False
    s.timeline_markers.clear()
    for frame,label in book['chapters']:s.timeline_markers.new(label,frame=frame+1)
    for channel,title in enumerate(['','音乐','机构','环境','赛道','备用','画面','技术标注及片名','中文字幕'],0):
        if channel:
            assert channels[channel].number==channel
            channels[channel].name=title
def insert_audio():
    for j,(fn,cn) in enumerate([
        ('01_Score','音乐'),('03_Mechanism','机构'),
        ('04_Space','空间与转场'),('05_Track','发动机与赛道')],1):
        p=project/'Audio'/(fn+'.wav')
        assert p.is_file()
        st=ed.strips.new_sound(cn,str(p),j,1)
        assert abs(st.frame_final_duration-book['frames'])<=1
        st.volume=1.;st.sound.filepath='//Audio/'+p.name
        st.color_tag=['COLOR_05','COLOR_04','COLOR_03','COLOR_06','COLOR_02'][j-1]
        st.show_waveform=True
def insert_visuals():
    missing=[]
    for j,t in enumerate(timeline):
        name=t['id'];media=project/'Media'/(name+'.mp4')
        ink=project/'Graphics'/(name+'.mov')
        for ch,path in ([(6,media),(7,ink)] if name in overlay else [(6,media)]):
            if not path.is_file():
                if not args.partial:raise FileNotFoundError(path)
                missing.append(path.name)
                continue
            title=('%02d  '%(j+1) if ch==6 else '＋ ')+t['title']
            item=ed.strips.new_movie(title,str(path),ch,t['start']+1)
            assert item and item.frame_final_start==t['start']+1
            assert item.frame_final_duration==t['n'],(name,ch,item.frame_final_duration,t['n'])
            assert abs(item.fps-30)<.001,item.fps
            item.filepath='//'+path.relative_to(project).as_posix()
            item.blend_type='REPLACE' if ch==6 else 'ALPHA_OVER'
            item.alpha_mode='STRAIGHT'
            item.colorspace_settings.name='sRGB'
            item.use_proxy=False
            item.color_tag='COLOR_05' if ch==6 else 'COLOR_02'
            if name=='Hero' and ch==6:item.color_tag='COLOR_06'
            say('Placed',path.name,item.frame_final_start,item.frame_final_end)
    if missing:say('Awaiting render',', '.join(missing))
def subtitles():
    for i,(a,b,txt) in enumerate(book['captions'],1):
        st=ed.strips.new_effect('字幕 %02d  '%i+txt,'TEXT',8,a+1,length=b-a)
        st.text=txt;st.font_size=64
        st.location=(.5,.067)
        st.alignment_x='CENTER';st.anchor_x='CENTER';st.anchor_y='CENTER'
        st.use_shadow=True;st.shadow_color=(0,0,0,.88)
        st.use_outline=True;st.outline_color=(.003,.006,.009,.78);st.outline_width=.047
        st.color_tag='COLOR_04'
    channels[8].mute=True
def finish():
    for st in ed.strips:st.select=False
    first=1
    ed.active_strip=next(q for q in ed.strips if q.channel==6 and q.frame_final_start<=first<q.frame_final_end)
    say('Set edit position',first)
    s.frame_current=first
    say('Set preview scale')
    for area in ctx.screen.areas:
        if area.type=='SEQUENCE_EDITOR':
            space=area.spaces.active
            if space.view_type=='PREVIEW':
                space.proxy_render_size='PROXY_50'
    say('Create project notes')
    s['Film']='108 s   /   3840 x 2160   /   30 fps'
    note=bpy.data.texts.new('00 · 影片剪辑说明.txt')
    note.write('迈凯伦塞纳  /  P15\n\n按 Shift + 左方向键回到第一帧，空格播放。\n'
        '通道 1 至 4 为同步混音的四个分轨，保持音量 1 即可。\n'
        '通道 6 是清洁版画面，通道 7 是透明标注、剖线和片名。\n'
        '通道 8 是可编辑的中文字幕，初始静音。开启后将直接烧录到画面。\n'
        '每一镜的独立场景位于 Scenes 文件夹。画面已完成调色，请使用标准显示变换。\n'
        '4K 序列在部分设备上需要生成代理才能实时播放。默认仅缩小预览。\n'
        '导出目标为本工程的 Exports 文件夹。\n')
    out=project/('Edit_Check.blend' if args.partial else 'Senna_Edit.blend')
    ctx.preferences.filepaths.save_version=0
    say("Writing blend",out)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    say('Saved',out,len(ed.strips),'strips')
ed=s.sequence_editor or s.sequence_editor_create()
channels={c.number:c for c in ed.channels}
if not args.review:
    setup();insert_audio();insert_visuals();subtitles();finish()
else:
    for st in ed.strips:
        if st.type in ('MOVIE','SOUND'):
            src=st.filepath if st.type=='MOVIE' else st.sound.filepath
            assert src.startswith('//') and Path(bpy.path.abspath(src)).is_file(),src
    say('Verified relative links',len(ed.strips))
    assert channels[8].mute and not any(channels[j].mute for j in range(1,8))
    assert len([st for st in ed.strips if st.type=='SOUND'])==4
    assert len([st for st in ed.strips if st.type=='TEXT'])==len(book['captions'])
    if not args.partial:
        assert len(ed.strips)==len(timeline)+len(overlay)+len(book['captions'])+4
    if args.audio_probe:
        fn=args.audio_probe.resolve()
        fn.parent.mkdir(exist_ok=True,parents=True)
        import time
        tmp=fn.with_name(fn.stem+'.'+str(os.getpid())+'.working.wav')
        assert not tmp.exists()
        assert 'FINISHED' in bpy.ops.sound.mixdown(filepath=str(tmp),container='WAV',codec='PCM',
            format='F32',mixrate=48000,split_channels=False,accuracy=1024)
        # The WAV writer finishes on a worker thread in Blender 5.2. Wait for
        # the final RIFF header before the background process exits.
        deadline=time.monotonic()+120.
        while time.monotonic()<deadline:
            time.sleep(.12)
            try:
                size=tmp.stat().st_size
                if size<100:continue
                with tmp.open('rb') as stream:header=stream.read(12)
                if header[:4]==b'RIFF' and int.from_bytes(header[4:8],'little')==size-8:
                    tmp.replace(fn);break
            except (FileNotFoundError,PermissionError):pass
        else:raise TimeoutError(str(tmp))
        say('Audio mixdown',fn.name,fn.stat().st_size)
screening()
