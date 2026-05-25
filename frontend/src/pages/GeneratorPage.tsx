import { useState, useEffect } from 'react'
import { generateVideoV2, getMyVideos, type VideoTask } from '../api'
import VideoPreview from '../components/VideoPreview'

const STYLES = [
  { key: '写实', label: '写实', icon: '🎬', desc: '真实自然风格', color: 'from-emerald-500 to-green-600' },
  { key: '电影感', label: '电影感', icon: '🎥', desc: '电影级质感', color: 'from-amber-500 to-yellow-600' },
  { key: '二次元', label: '二次元', icon: '🌸', desc: '动漫风格', color: 'from-pink-500 to-rose-600' },
  { key: '水墨风', label: '水墨风', icon: '🖌️', desc: '中国水墨画', color: 'from-gray-400 to-gray-600' },
  { key: '赛博朋克', label: '赛博朋克', icon: '🤖', desc: '未来科幻风', color: 'from-cyan-500 to-blue-600' },
];

const RESOLUTIONS = [
  { label: '横屏 16:9', width: 1920, height: 1080, icon: '🖥️' },
  { label: '竖屏 9:16', width: 1080, height: 1920, icon: '📱' },
  { label: '方形 1:1', width: 1024, height: 1024, icon: '⬜' },
];

const DURATIONS = [3, 5, 10];

export default function GeneratorPage() {
  const [mode, setMode] = useState<'fast' | 'smart'>('smart');
  const [prompt, setPrompt] = useState('');
  const [style, setStyle] = useState('写实');
  const [resolutionIdx, setResolutionIdx] = useState(0);
  const [duration, setDuration] = useState(5);
  const [generating, setGenerating] = useState(false);
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [history, setHistory] = useState<VideoTask[]>([]);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [previewTask, setPreviewTask] = useState<VideoTask | null>(null);

  useEffect(() => { loadHistory(); }, []);

  const loadHistory = async () => {
    try {
      const videos = await getMyVideos();
      setHistory(videos);
      if (videos.length > 0 && !videoUrl) {
        const last = videos[0];
        if (last.video_url) setVideoUrl(last.video_url);
      }
    } catch {} finally {
      setLoadingHistory(false);
    }
  };

  const handleGenerate = async () => {
    if (!prompt.trim()) return;
    setGenerating(true);
    setPreviewTask(null);
    try {
      const res = getResolution();
      const task = await generateVideoV2({
        topic: prompt.trim(), style, width: res.width, height: res.height, duration,
      });
      setPreviewTask(task);
      if (task.video_url) setVideoUrl(task.video_url);
      await loadHistory();
    } catch (err: any) { alert('生成失败: ' + err.message); }
    finally { setGenerating(false); }
  };

  const handleGenerateV2 = async () => {
    if (!prompt.trim()) return;
    setGenerating(true); setPreviewTask(null);
    try {
      const res = getResolution();
      const task = await generateVideoV2({
        topic: prompt.trim(), style, width: res.width, height: res.height,
      });
      setPreviewTask(task);
      if (task.video_url) setVideoUrl(task.video_url);
      await loadHistory();
    } catch (err: any) { alert('生成失败: ' + err.message); }
    finally { setGenerating(false); }
  };

  const getResolution = () => RESOLUTIONS[resolutionIdx];

  const viewVideo = (task: VideoTask) => {
    setPreviewTask(task);
    if (task.video_url) setVideoUrl(task.video_url);
  };

  const isSmart = mode === 'smart';
  const currentHandler = isSmart ? handleGenerateV2 : handleGenerate;

  return (
    <div className="max-w-7xl mx-auto p-4 lg:p-6 space-y-6">
      {/* Mode tabs */}
      <div className="flex gap-2">
        <button onClick={() => setMode('smart')}
          className={`px-5 py-2 rounded-lg text-sm font-medium transition-all cursor-pointer ${
            isSmart ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white' : 'bg-gray-800 text-gray-400 hover:text-white'}`}>
          智能成片 (AI 全自动)
        </button>
        <button onClick={() => setMode('fast')}
          className={`px-5 py-2 rounded-lg text-sm font-medium transition-all cursor-pointer ${
            !isSmart ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white' : 'bg-gray-800 text-gray-400 hover:text-white'}`}>
          快速生成
        </button>
      </div>

      {/* Main grid */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Left: Input panel */}
        <div className="space-y-5">
          <h2 className="text-xl font-semibold flex items-center gap-2">
            <span className="w-1 h-6 rounded-full bg-purple-500" />
            {isSmart ? '智能成片' : '快速生成'}
            {isSmart && <span className="text-xs text-purple-400 font-normal ml-1">AI 脚本 + 搜图 + 配音 + 字幕</span>}
          </h2>

          {/* Input area - different for smart vs fast */}
          <div className="space-y-1.5">
            <label className="text-sm text-gray-400">{isSmart ? '视频主题' : '提示词 (Prompt)'}</label>
            <textarea
              value={prompt}
              onChange={e => setPrompt(e.target.value)}
              placeholder={isSmart
                ? '输入视频主题，AI 自动生成一切。例如：人工智能发展史、番茄炒蛋教程、巴黎旅游攻略...'
                : '描述你想生成的视频内容，例如：一只猫在阳光下的花园里漫步...'}
              rows={4}
              className="w-full px-4 py-3 rounded-xl bg-gray-800/50 border border-gray-700 text-white placeholder-gray-500 focus:outline-none focus:border-purple-500 transition-colors resize-none text-sm"
            />
            {isSmart && <p className="text-xs text-gray-600">AI 将：生成脚本 → 搜索素材 → 配音 → 字幕 → 合成视频（约 30-60s）</p>}
          </div>

          {/* Style selector */}
          <div>
            <label className="text-sm text-gray-400 mb-2 block">视觉风格</label>
            <div className="grid grid-cols-5 gap-2">
              {STYLES.map(s => (
                <button key={s.key} onClick={() => setStyle(s.key)}
                  className={`p-3 rounded-xl border text-center transition-all cursor-pointer ${
                    style === s.key
                      ? `bg-gradient-to-br ${s.color} border-transparent shadow-lg scale-105`
                      : 'bg-gray-800/50 border-gray-700 hover:border-gray-500'}`}>
                  <div className="text-xl mb-0.5">{s.icon}</div>
                  <div className="text-xs font-medium">{s.label}</div>
                  {!isSmart && <div className="text-[10px] opacity-70 mt-0.5">{s.desc}</div>}
                </button>
              ))}
            </div>
          </div>

          {/* Resolution */}
          <div>
            <label className="text-sm text-gray-400 mb-2 block">分辨率</label>
            <div className="flex gap-2">
              {RESOLUTIONS.map((r, i) => (
                <button key={i} onClick={() => setResolutionIdx(i)}
                  className={`flex-1 py-2.5 rounded-lg border text-sm text-center transition-all cursor-pointer ${
                    resolutionIdx === i ? 'bg-purple-500/20 border-purple-500 text-purple-300' : 'bg-gray-800/50 border-gray-700 hover:border-gray-500'}`}>
                  <span className="mr-1">{r.icon}</span>{r.label}
                  <div className="text-[10px] opacity-60">{r.width}x{r.height}</div>
                </button>
              ))}
            </div>
          </div>

          {/* Duration (only for fast mode) */}
          {!isSmart && (
            <div>
              <label className="text-sm text-gray-400 mb-2 block">时长: <span className="text-purple-400 font-semibold">{duration}s</span></label>
              <div className="flex gap-2">
                {DURATIONS.map(d => (
                  <button key={d} onClick={() => setDuration(d)}
                    className={`flex-1 py-2 rounded-lg border text-sm transition-all cursor-pointer ${
                      duration === d ? 'bg-purple-500/20 border-purple-500 text-purple-300' : 'bg-gray-800/50 border-gray-700 hover:border-gray-500'}`}>
                    {d} 秒
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Generate button */}
          <button onClick={currentHandler} disabled={generating || !prompt.trim()}
            className={`w-full py-3 rounded-xl font-semibold text-white transition-all cursor-pointer ${
              generating ? 'bg-purple-600 animate-pulse' : 'bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 shadow-lg shadow-purple-500/25'
            } disabled:opacity-50 disabled:cursor-not-allowed`}>
            {generating ? (
              <span className="flex items-center justify-center gap-2">
                <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                {isSmart ? 'AI 生成脚本/素材/配音/视频... (约30-60s)' : 'AI 正在生成视频...'}
              </span>
            ) : (
              <span className="flex items-center justify-center gap-2">
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                {isSmart ? '生成智能视频' : '生成视频'}
              </span>
            )}
          </button>
        </div>

        {/* Right: Preview */}
        <div className="space-y-3">
          <h2 className="text-xl font-semibold flex items-center gap-2">
            <span className="w-1 h-6 rounded-full bg-cyan-500" />预览区
          </h2>
          <VideoPreview videoUrl={videoUrl} isLoading={generating} />
          {previewTask && (
            <div className="p-3 rounded-xl bg-gray-800/50 border border-gray-700 text-sm space-y-1">
              <div className="flex justify-between">
                <span className="text-gray-400">状态</span>
                <span className={`font-medium ${previewTask.status === 'completed' ? 'text-green-400' : previewTask.status === 'processing' ? 'text-yellow-400' : previewTask.status === 'failed' ? 'text-red-400' : 'text-gray-500'}`}>
                  {previewTask.status === 'completed' ? '已完成' : previewTask.status === 'processing' ? '生成中...' : previewTask.status === 'failed' ? '失败' : previewTask.status}
                </span>
              </div>
              <div className="flex justify-between"><span className="text-gray-400">风格</span><span>{previewTask.style}</span></div>
              <div className="flex justify-between"><span className="text-gray-400">分辨率</span><span>{previewTask.width} x {previewTask.height}</span></div>
              <div className="flex justify-between"><span className="text-gray-400">主题</span><span className="truncate max-w-[200px]">{previewTask.prompt}</span></div>
              {previewTask.video_url && (
                <a href={previewTask.video_url} download className="inline-block mt-2 px-3 py-1.5 rounded-lg bg-cyan-500/20 text-cyan-400 text-xs hover:bg-cyan-500/30 transition-colors">
                  下载视频
                </a>
              )}
            </div>
          )}
        </div>
      </div>

      {/* History */}
      <div>
        <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
          <span className="w-1 h-6 rounded-full bg-yellow-500" />生成历史
          <span className="text-sm text-gray-500 font-normal">({history.length} 个视频)</span>
        </h2>
        {loadingHistory ? (
          <div className="text-center py-8 text-gray-500">加载中...</div>
        ) : history.length === 0 ? (
          <div className="text-center py-12 bg-gray-800/30 rounded-xl border border-gray-800">
            <p className="text-gray-500">还没有生成过视频</p>
          </div>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-3">
            {history.map(task => (
              <button key={task.id} onClick={() => viewVideo(task)}
                className={`text-left p-3 rounded-xl border transition-all cursor-pointer ${previewTask?.id === task.id ? 'bg-purple-500/10 border-purple-500/50' : 'bg-gray-800/30 border-gray-700/50 hover:border-gray-600'}`}>
                <div className="aspect-video rounded-lg bg-gray-800 mb-2 flex items-center justify-center overflow-hidden">
                  {task.video_url
                    ? <video src={task.video_url} className="w-full h-full object-cover opacity-60" muted />
                    : <svg className="w-8 h-8 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>}
                </div>
                <div className="text-xs text-gray-400 truncate">{task.prompt || '(无提示词)'}</div>
                <div className="flex items-center justify-between mt-1">
                  <span className={`text-[10px] px-1.5 py-0.5 rounded ${task.status === 'completed' ? 'bg-green-500/20 text-green-400' : task.status === 'processing' ? 'bg-yellow-500/20 text-yellow-400' : 'bg-gray-500/20 text-gray-400'}`}>
                    {task.status === 'completed' ? '完成' : task.status}
                  </span>
                  <span className="text-[10px] text-gray-500">{task.style}</span>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
