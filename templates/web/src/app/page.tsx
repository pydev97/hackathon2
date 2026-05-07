export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-8">
      <h1 className="text-4xl font-bold">Welcome to {{PROJECT_NAME}}</h1>
      <p className="mt-4 text-gray-600">
        Backend API:{' '}
        <a href="http://localhost:8000/docs" className="text-blue-600 underline">
          http://localhost:8000/docs
        </a>
      </p>
      <a href="/login" className="mt-8 rounded bg-blue-600 px-4 py-2 text-white">
        Go to Login
      </a>
    </main>
  );
}
