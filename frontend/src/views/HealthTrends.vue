<template>
  <div>
    <div class="page-header">
      <h2>趋势分析</h2>
      <p>查看健康指标的变化趋势</p>
    </div>

    <el-card>
      <el-form :inline="true">
        <el-form-item label="成员">
          <el-select v-model="query.member_id" @change="fetchTrend">
            <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类别">
          <el-select v-model="query.category_id" @change="onCategoryChange">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="指标">
          <el-select v-model="query.metric_id" @change="fetchTrend">
            <el-option v-for="m in metrics" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
      </el-form>

      <div ref="chartRef" style="height: 400px; margin-top: 20px;"></div>

      <el-empty v-if="!trendData" description="选择成员和指标查看趋势" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getMembers } from '../api/members'
import { getCategories, getMetrics, getTrends } from '../api/health'

const members = ref([])
const categories = ref([])
const metrics = ref([])
const trendData = ref(null)
const chartRef = ref(null)
let chart = null

const query = ref({ member_id: null, category_id: null, metric_id: null })

const onCategoryChange = async (categoryId) => {
  const { data } = await getMetrics(categoryId)
  metrics.value = data
  query.value.metric_id = null
}

const fetchTrend = async () => {
  if (!query.value.member_id || !query.value.metric_id) return
  const { data } = await getTrends({
    member_id: query.value.member_id,
    metric_id: query.value.metric_id,
  })
  trendData.value = data
  await nextTick()
  renderChart(data)
}

const renderChart = (data) => {
  if (!chartRef.value) return
  if (!chart) chart = echarts.init(chartRef.value)

  const dates = data.data.map(d => d.date)
  const values = data.data.map(d => d.value)

  const option = {
    title: { text: `${data.metric_name} (${data.unit})`, left: 'center' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: dates },
    yAxis: { type: 'value', name: data.unit },
    series: [
      { type: 'line', data: values, smooth: true, markLine: {} },
    ],
    visualMap: undefined,
  }

  if (data.reference_low != null && data.reference_high != null) {
    option.series[0].markLine = {
      silent: true,
      lineStyle: { type: 'dashed' },
      data: [
        { yAxis: data.reference_low, name: '下限', label: { formatter: '下限: {c}' } },
        { yAxis: data.reference_high, name: '上限', label: { formatter: '上限: {c}' } },
      ],
    }
  }

  chart.setOption(option, true)
}

onMounted(async () => {
  const [membersRes, categoriesRes] = await Promise.all([getMembers(), getCategories()])
  members.value = membersRes.data
  categories.value = categoriesRes.data
})
</script>
