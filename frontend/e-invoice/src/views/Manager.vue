<template>
    <div>
        <!-- header -->
        <div style="height: 80px; border-bottom: 1px solid #eee; background-color: rgb(182, 121, 223); display: flex; align-items: center;">
            <div style="display: flex; align-content: center; padding-left: 20px;">
                <img style="width: 40px; height: 40px; border-radius: 10%;" src="@/assets/imgs/logo.jpg" alt=""> 
                <span style="font-size: 20px; font-weight: bold; color: black; margin-left: 5px;">
                    E-INVOICE
                </span>
            </div>
        </div>
        <!-- end of header --> 
        
        <!-- below area -->
        <div style="display: flex;">
            <!-- Navigation -->
            <div style="width: 240px;">
                <el-menu default-active="1">
                    <el-menu-item index="/manager/home">Homepage</el-menu-item>
                    <el-sub-menu index="1">
                        <template #title>
                            <el-icon><location /></el-icon>
                            <span>Homepage</span>
                        </template>
                    </el-sub-menu>
                </el-menu>        
            </div>
            <!-- end of Navigation -->

            <!-- Data rendering -->
            <div>
                 
            </div>
            <!-- end of data rendering -->
        </div>
        <!-- end of below area -->
    </div>
</template>

<script setup>

</script>