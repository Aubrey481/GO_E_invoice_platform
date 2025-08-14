<template>
  <div class="home-container">

    <!-- Top welcome title -->
    <h2 class="welcome-title">
      Welcome to <span class="brand-name">GO E-invoice !</span>
    </h2>

    <!-- Top carousel -->
    <div class="carousel-box">
      <el-carousel
        :interval="3000"
        type="fade"
        height="280px"
        autoplay
        arrow="hover"
        trigger="click"
      >
        <el-carousel-item v-for="(item, index) in carouselImages" :key="index">
          <img :src="item" class="carousel-img" />
        </el-carousel-item>
      </el-carousel>
    </div>

    <!--  Intro card -->
    <div class="intro-card">
      <p class="intro-paragraph">
        GO E-invoice is a one-stop electronic invoice service platform designed to simplify, secure, and accelerate your invoicing needs.
      </p>
      <p class="intro-paragraph">
        We are committed to providing a <strong>safe, efficient, and intelligent</strong> invoice management experience. Here’s what we offer:
      </p>

      <!--  Feature list -->
      <ul class="feature-list">
        <li><strong>Create invoice:</strong> Quickly fill out and generate standardized invoices</li>
        <li><strong>Verify invoice:</strong> Ensure authenticity by verifying invoices online</li>
        <li><strong>Send invoice:</strong> One-click delivery to customer emails</li>
        <li><strong>My invoices:</strong> Centrally manage all your issued or received invoices</li>
        <li><strong>Invoice history:</strong> Browse and search all past records</li>
        <li><strong>Personal homepage:</strong> Update user info and account settings</li>
      </ul>

      <p class="intro-paragraph">
        Whether you're a business or an individual, <strong>GO E-invoice</strong> is your trusted partner for modern invoicing.
      </p>
    </div>
  </div>
</template>

<script setup>
// Import Vue API and carousel images
import { ref } from 'vue'
import banner1 from '@/assets/imgs/banner1.jpg'
import banner2 from '@/assets/imgs/banner2.jpg'
import banner3 from '@/assets/imgs/banner3.png'
import banner4 from '@/assets/imgs/banner4.png'

// Carousel image array
const carouselImages = ref([banner1, banner2, banner3,banner4])
</script>

<style scoped>
/* Page background & padding */
.home-container {
  background-color: #dbf4ff;
  min-height: calc(100vh - 100px);
  padding: 10px 20px;
}

/*  Top welcome title style */
.welcome-title {
  font-size: 36px;
  font-weight: 800;
  text-align: center;
  letter-spacing: 1px;
  margin-bottom: 24px;
  margin-top: 10px;
  color: #2a2a2a;
  font-family: "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
}

/* Brand name color */
.brand-name {
  color: #3a8dff;
}

/* Carousel container */
.carousel-box {
  max-width: 1400px;
  margin: 0 auto 40px auto;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

/* Carousel image style */
.carousel-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/*  Intro card style */
.intro-card {
  max-width: 1200px;
  margin: 0 auto;
  background: #ffffffcc;
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

/*  Paragraph style */
.intro-paragraph {
  font-size: 15px;
  line-height: 1.7;
  color: #444;
  margin-bottom: 16px;
}

/* Feature list style */
.feature-list {
  padding-left: 20px;
  margin-bottom: 16px;
  font-size: 15px;
  color: #444;
  line-height: 1.8;
}
</style>
