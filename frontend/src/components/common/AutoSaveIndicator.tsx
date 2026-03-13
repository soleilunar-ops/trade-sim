interface AutoSaveIndicatorProps {
  status: 'saved' | 'saving' | 'error';
  lastSaved?: Date | null;
}

export default function AutoSaveIndicator({ status, lastSaved }: AutoSaveIndicatorProps) {
  const getTimeAgo = () => {
    if (!lastSaved) return '';
    const diff = Math.floor((Date.now() - lastSaved.getTime()) / 1000);
    if (diff < 10) return '방금';
    if (diff < 60) return `${diff}초 전`;
    return `${Math.floor(diff / 60)}분 전`;
  };

  if (status === 'saving') {
    return (
      <div className="flex items-center gap-1.5 text-xs text-blue-500">
        <div className="w-3 h-3 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
        저장 중...
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div className="text-xs text-red-500">
        저장 실패 — 다시 시도해주세요
      </div>
    );
  }

  return (
    <div className="text-xs text-slate-400">
      자동 저장됨 {getTimeAgo() && `(${getTimeAgo()})`}
    </div>
  );
}
