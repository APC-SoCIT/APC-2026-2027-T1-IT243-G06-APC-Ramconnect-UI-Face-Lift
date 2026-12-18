<template>
  <header class="bg-apc-navy border-b border-white/10 sticky top-0 z-40 backdrop-blur-md bg-opacity-95">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center h-16 sm:h-20">
        <!-- Logo & Title -->
        <router-link to="/" class="flex items-center space-x-3 group">
          <div class="w-10 h-10 sm:w-12 sm:h-12 rounded-full bg-apc-navy flex items-center justify-center border-2 border-apc-gold shadow-md group-hover:scale-105 transition-transform">
            <svg viewBox="0 0 100 100" class="w-8 h-8 text-apc-gold">
              <circle cx="50" cy="50" r="46" fill="#0B1E3D" stroke="#FDB813" stroke-width="3"/>
              <path d="M50 20 L75 75 L60 75 L50 48 L40 75 L25 75 Z" fill="#FDB813" />
              <circle cx="50" cy="38" r="8" fill="#0B1E3D" stroke="#FDB813" stroke-width="2"/>
            </svg>
          </div>
          <div>
            <div class="flex items-center space-x-2">
              <span class="text-white font-bold tracking-tight text-base sm:text-lg">Asia Pacific College</span>
              <span class="text-xs bg-apc-gold text-apc-navy font-extrabold px-1.5 py-0.5 rounded shadow-sm uppercase tracking-wider">RamConnect</span>
            </div>
            <p class="text-slate-300 text-xs hidden sm:block">Online Admissions & Student Intake Portal</p>
          </div>
        </router-link>
      </div>
    </div>
  </header>
</template>
