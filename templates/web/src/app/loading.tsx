export default function Loading() {
  return (
    <div className="flex min-h-screen items-center justify-center" role="status" aria-busy="true">
      <span className="text-gray-500">Loading...</span>
    </div>
  );
}
