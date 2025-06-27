<template>
    <div>
        <!-- header -->
        <div style="height: 80px; border-bottom: 1px solid #eee; background-color: rgb(123, 213, 240); display: flex; align-items: center;">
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
                <el-menu default-active="/manage/home" style="min-height: calc(100vh - 80px); background-color: rgb(212, 212, 220)">
                    <el-menu-item index="/manager/home"><el-icon><House /></el-icon> Homepage</el-menu-item>
                    <el-sub-menu index="1">
                        <template #title>
                            <el-icon><Document /></el-icon>
                            <span>Navigator 1</span>
                        </template>
                    </el-sub-menu>
                    <el-menu-item index="2">
                        <el-icon><icon-menu /></el-icon>
                        <span>Navigator 2</span>
                    </el-menu-item>
                    <el-menu-item index="3">
                        <el-icon><icon-menu /></el-icon>
                        <span>Navigator 3</span>
                    </el-menu-item>
                    <el-menu-item index="4">
                        <el-icon><icon-menu /></el-icon>
                        <span>Navigator 4</span>
                    </el-menu-item>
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