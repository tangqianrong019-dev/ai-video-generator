interface Props {
  videoUrl: string | null;
  isLoading: boolean;
}

export default function VideoPreview({ videoUrl, isLoading }: Props) {
  return (
    <div className="relative rounded-xl overflow-hidden bg-gray-900 border border-gray-700 aspect-video flex items-center justify-center">
      {isLoading ? (
        <div className="text-center">
          <div className="w-16 h-16 mx-auto mb-3 border-4 border-purple-500 border-t-transparent rounded-full animate-spin" />
          <p className="text-gray-400 text-sm">AI 正在生成视频...</p>
        </div>
      ) : videoUrl ? (
        <video
          key={videoUrl}
          className="w-full h-full object-contain"
          controls
          autoPlay
          playsInline
        >
          <source src={videoUrl} type="video/mp4" />
        </video>
      ) : (
        <div className="text-center p-8">
          <svg className="w-20 h-20 mx-auto mb-4 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
          </svg>
          <p className="text-gray-500 text-lg mb-1">视频预览区</p>
          <p className="text-gray-600 text-sm">输入提示词并点击生成，视频将在这里播放</p>
        </div>
      )}
    </div>
  );
}
