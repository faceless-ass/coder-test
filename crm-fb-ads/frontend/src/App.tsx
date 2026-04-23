import React from 'react'

function App() {
  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-bold text-gray-900">
            CRM FB AdsPower
          </h1>
          <p className="mt-2 text-sm text-gray-600">
            Система управления Facebook-аккаунтами через AdsPower
          </p>
        </div>
      </header>
      
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="border-4 border-dashed border-gray-200 rounded-lg h-96 flex items-center justify-center">
            <div className="text-center">
              <h2 className="text-xl font-semibold text-gray-700">
                Добро пожаловать в CRM
              </h2>
              <p className="mt-2 text-gray-500">
                Frontend интерфейс находится в разработке
              </p>
              <div className="mt-4 space-y-2">
                <p className="text-sm text-gray-600">Доступные API endpoints:</p>
                <ul className="text-xs text-blue-600 space-y-1">
                  <li>GET /api/v1/accounts - Список аккаунтов</li>
                  <li>GET /api/v1/agencies - Список агентств</li>
                  <li>GET /api/v1/proxies - Список прокси</li>
                  <li>GET /api/v1/adspower-profiles - Профили AdsPower</li>
                  <li>GET /api/v1/dashboard/stats - Статистика дашборда</li>
                  <li>POST /api/v1/auth/login - Авторизация</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}

export default App
