    $(document).ready(function(){
        $('#tblmasteritem').on("click","#a",function(){
           var tr=$(this).closest("tr");
           var name=tr.find("td").eq(0).text().trim();
           $('#exampleModal').modal()
        })
    })

