/* 原 400qa.html 内联脚本 */
$(document).ready(function() {
	
	$('.appimgsize > img').each(function(i) {
       	var imghd = $(this).height();
		var imgwd = $(this).width();
		$(this).css({left:88/2 - imgwd/2,top:62/2 - imghd/2 });
    });
	
	$('.app_hide').jCarouselLite({
		btnPrev: '.abtn_l',
		btnNext: '.abtn_r',
		visible:10,
	});
	
	$('.crm').ts({
		tsclass:'tsbox',
		text:"记录所有来访客户，帮助企业管理客户、及时监控、保障客户资源的有效性。"
		,w:300
		,bg:"#000"
	})
	
	$('.boda400').ts({
		tsclass:'tsbox',
		text:"“400电话业务”又称主叫、被叫分摊付费业务，是电信运营商为客户提供一个全国范围内的少数接入号码，在全国任何范围内只需拨打，不需要加拨区号，无需支付长途费用。"
		,w:300
		,bg:"#000"
	})
	
	$('.guanli').ts({
		tsclass:'tsbox',
		text:"每一个400用户，都有一个独立的管理后台，用户可以随时登录查询业务使用情况，并根据需要作相应的设置。"
		,w:300
		,bg:"#000"
	})
	
	$('.tongjifenix').ts({
		tsclass:'tsbox',
		text:"平台提供详细的来电时间、来电区域、来电时长数据，为广告投放效果分析提供依据。"
		,w:300
		,bg:"#000"
	})
	
	$('.ecm').ts({
		tsclass:'tsbox',
		text:"整合400电话、CRM、营销推广平台、在线电话、统计分析等增值业务，提供企业通讯信息综合平台，从而有效的提高了工作效率和企业对资源的利用率、降低运营成本。"
		,w:300
		,bg:"#000"
	})
	
})

$('.gbpng').click(function(){
	$('.appsx').fadeOut(300);	
});
