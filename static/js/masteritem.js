    $(document).ready(function(){
        $('#tblmasteritem').on("click","#a",function(){
           var tr=$(this).closest("tr");
           var name=tr.find("td").eq(0).text().trim();
           $.ajax({
            url:'/items/messages',
            type: 'POST',
            data:{'name':name},
            success:function(res){
                alert(res.status)
            }
           })

 
        })
    })